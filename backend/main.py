from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import distinct
from typing import List
import time
from .database import get_db, engine
from . import models, schemas
from .routers import dialogue
from .config import logger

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
    db: Session = Depends(get_db)):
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
    db: Session = Depends(get_db)):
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

@app.on_event("startup")
async def startup_event():
    logger.info("Application started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutting down")
