from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import distinct
from typing import List
import time
import asyncio
import re
import random
from pathlib import Path
from pydantic import BaseModel
from dotenv import load_dotenv
import os
from .database import get_db, engine
from . import models, schemas
from .routers import dialogue
from .config import logger

# Load .env file FIRST THING!
load_dotenv()
logger.info(f"ARK_API_KEY loaded: {os.getenv('ARK_API_KEY')[:10] if os.getenv('ARK_API_KEY') else None}...")
logger.info(f"VOLC_BASE_URL: {os.getenv('VOLC_BASE_URL')}")

# NOW import llm_client!
from llm_volc_responses.client import llm_client

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="场景化词汇学习工具API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含对话生成路由
app.include_router(dialogue.router)

# 静态列表（和test_random_scene.py一致）
TENSES = "一般现在时,一般过去时,一般将来时,现在进行时,过去进行时,将来进行时,现在完成时,过去完成时"
GERUND_CATS = "规则管控类,合作互动类,取舍选择类,增减分配类,学习吸收类,创造建设类,破坏损耗类,回报付出类,比较对比类,储存留存类,消除弥补类,参与投入类,批评指责类,鼓励倡导类"
PATTERN_CATS = "观点表达类,建议推荐类,请求求助类,询问探询类,意愿打算类,情感态度类,条件假设类,总结逻辑类,引用陈述类,要求义务类,特殊句式类,日常交际类"

def load_relevant_doc_content(scene: str, topic: str) -> str:
    """Load only relevant sections from 场景常用单词.md for current scene/topic"""
    doc_path = Path(__file__).parent.parent / "场景常用单词.md"
    if not doc_path.exists():
        return ""
    
    content = doc_path.read_text(encoding="utf-8")
    # Map to possible scene headers in doc
    scene_header_map = {
        "校园学习": "校园学习场景",
        "日常生活": "日常生活场景",
        "职场工作": "职场工作场景",
        "科技网络": "科技网络场景",
        "自然环境": "自然环境场景",
        "健康医疗": "健康医疗场景",
        "社会民生": "社会民生场景",
        "文化娱乐": "文化娱乐场景",
        "经济商业": "经济商业场景"
    }
    target_scene_header = scene_header_map.get(scene, scene)
    
    # Extract scene section
    scene_sections = re.split(r"# (一、|二、|三、|四、|五、|六、|七、|八、|九、)", content)
    relevant_scene = ""
    for i in range(1, len(scene_sections), 2):
        sec_num = scene_sections[i]
        sec_content = scene_sections[i+1] if (i+1) < len(scene_sections) else ""
        if target_scene_header in sec_content:
            relevant_scene = sec_num + sec_content
            break
    
    # Extract relevant topic from scene section
    if not relevant_scene:
        return ""
    
    # Try to find the topic (note: doc topics might not match exactly, use best effort)
    topic_sections = re.split(r"## 细分主题 \d+：", relevant_scene)
    if len(topic_sections) > 1:
        # Just take the first topic section as fallback if no exact match
        relevant_topic = topic_sections[1].strip()
        # Take first 1500 chars to keep it short
        return relevant_topic[:1500]
    return relevant_scene[:1500]

# 请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"Request started: {request.method} {request.url.path}")
    
    try:
        response = await call_next(request)
        process_time = (time.time() - start_time) * 1000
        logger.info(f"Request completed: {request.method} {request.url.path} - Status: {response.status_code} - Time: {process_time:.2f}ms")
        return response
    except Exception as e:
        process_time = (time.time() - start_time) * 1000
        logger.error(f"Request failed: {request.method} {request.url.path} - Error: {str(e)} - Time: {process_time:.2f}ms")
        raise

@app.get("/api/scenes", response_model=List[str])
def get_scenes(db: Session = Depends(get_db)):
    logger.debug("Getting scenes list")
    try:
        scenes = db.query(distinct(models.SceneWord.scene)).all()
        result = [s[0] for s in scenes]
        logger.info(f"Scenes retrieved: {len(result)} scenes")
        return result
    except Exception as e:
        logger.error(f"Error getting scenes: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get scenes")

@app.get("/api/scenes/{scene}/topics", response_model=List[str])
def get_topics(scene: str, db: Session = Depends(get_db)):
    logger.debug(f"Getting topics for scene: {scene}")
    try:
        topics = db.query(distinct(models.SceneWord.topic)).filter(
            models.SceneWord.scene == scene
        ).all()
        result = [t[0] for t in topics]
        logger.info(f"Topics retrieved for {scene}: {len(result)} topics")
        return result
    except Exception as e:
        logger.error(f"Error getting topics for {scene}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get topics")

@app.get("/api/words", response_model=List[schemas.SceneWordResponse])
def get_words(
    scene: str,
    topic: str,
    offset: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    logger.debug(f"Getting words for {scene} - {topic}, offset={offset}, limit={limit}")
    try:
        words = db.query(models.SceneWord).filter(
            models.SceneWord.scene == scene,
            models.SceneWord.topic == topic
        ).offset(offset).limit(limit).all()
        logger.info(f"Words retrieved for {scene} - {topic}: {len(words)} words")
        return words
    except Exception as e:
        logger.error(f"Error getting words for {scene} - {topic}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get words")

@app.post("/api/words", response_model=schemas.SceneWordResponse)
def create_word(word: schemas.SceneWordCreate, db: Session = Depends(get_db)):
    logger.info(f"Creating new word: {word.word} in {word.scene} - {word.topic}")
    try:
        db_word = models.SceneWord(**word.model_dump())
        db.add(db_word)
        db.commit()
        db.refresh(db_word)
        logger.info(f"Word created successfully: ID={db_word.id}")
        return db_word
    except Exception as e:
        logger.error(f"Error creating word {word.word}: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create word")

@app.get("/api/examples", response_model=List[schemas.ExampleParagraphResponse])
def get_examples(
    scene: str,
    topic: str,
    offset: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    logger.debug(f"Getting examples for {scene} - {topic}, offset={offset}, limit={limit}")
    try:
        examples = db.query(models.ExampleParagraph).filter(
            models.ExampleParagraph.scene == scene,
            models.ExampleParagraph.topic == topic
        ).offset(offset).limit(limit).all()
        logger.info(f"Examples retrieved for {scene} - {topic}: {len(examples)} examples")
        return examples
    except Exception as e:
        logger.error(f"Error getting examples for {scene} - {topic}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get examples")

class GenerateExampleRequest(BaseModel):
    scene: str
    topic: str

@app.post("/api/examples/generate", response_model=schemas.ExampleParagraphResponse)
async def generate_example(req: GenerateExampleRequest, db: Session = Depends(get_db)):
    logger.info(f"Generating AI example for {req.scene} - {req.topic}")
    try:
        # Get words from database for this scene/topic
        words = db.query(models.SceneWord).filter(
            models.SceneWord.scene == req.scene,
            models.SceneWord.topic == req.topic
        ).limit(8).all()
        word_list = [word.word for word in words]
        
        # Load relevant doc content
        doc_content = load_relevant_doc_content(req.scene, req.topic)
        
        # Build prompt (same as test_random_scene.py)
        user_query = f"""任务上下文：
场景：{req.scene}
主题：{req.topic}
要求：自然流畅的应试对话
词汇：{', '.join(word_list)}

输出模板（严格遵循）：
本次复习对话：随机抽取场景：{req.scene}
人物：A（贴合场景身份）、B（贴合场景身份）
对话（8-12轮，每轮结构：
[角色]：[英文原句]
【使用句型】[文档原句型+分类]
【核心词汇】[动名词（14大类）]
【所用时态】[8大时态]
翻译：[中文释义]）

配套复盘清单：
一、对话收录动名词词汇及分类（逐条）
二、对话使用高分句型汇总（逐条：分类+原句型）
三、覆盖时态&场景用法：
- 一般现在时：长期常态
- 一般过去时：过去单次经历
- 一般将来时：未来计划
- 现在进行时：当下行为
- 过去进行时：过去某时刻进行
- 将来进行时：将来某时段持续
- 现在完成时：过去到当下积累
- 过去完成时：过去动作前完成

格式规范：
- 标题固定，对话编号连续
- 标注顺序：【使用句型】→【核心词汇】→【所用时态】
- 词汇/句型来自文档
- 场景名称用9大一级场景原文

参考数据：
时态：{TENSES}
动名词分类：{GERUND_CATS}
句型分类：{PATTERN_CATS}
---
文档素材（仅参考）：
{doc_content}
"""
        
        # Generate example using LLM
        session_id = f"example-{random.randint(1000, 9999)}"
        response = await llm_client.invoke(session_id=session_id, user_query=user_query)
        await llm_client.clear_session(session_id)
        # Log the generated example!
        logger.info(f"Generated AI example:\n{response}")
        
        # Save to database
        db_example = models.ExampleParagraph(
            scene=req.scene,
            topic=req.topic,
            example=response
        )
        db.add(db_example)
        db.commit()
        db.refresh(db_example)
        
        logger.info(f"AI example generated successfully: ID={db_example.id}")
        return db_example
    except Exception as e:
        logger.error(f"Error generating AI example: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Failed to generate AI example")

@app.on_event("startup")
async def startup_event():
    logger.info("Application started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutting down")
