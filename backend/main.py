from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import distinct
from typing import List
from .database import get_db, engine
from . import models, schemas
from .routers import dialogue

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

@app.get("/api/scenes", response_model=List[str])
def get_scenes(db: Session = Depends(get_db)):
    scenes = db.query(distinct(models.SceneWord.scene)).all()
    return [s[0] for s in scenes]

@app.get("/api/scenes/{scene}/topics", response_model=List[str])
def get_topics(scene: str, db: Session = Depends(get_db)):
    topics = db.query(distinct(models.SceneWord.topic)).filter(
        models.SceneWord.scene == scene
    ).all()
    return [t[0] for t in topics]

@app.get("/api/words", response_model=List[schemas.SceneWordResponse])
def get_words(
    scene: str,
    topic: str,
    offset: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)):
    words = db.query(models.SceneWord).filter(
        models.SceneWord.scene == scene,
        models.SceneWord.topic == topic
    ).offset(offset).limit(limit).all()
    return words

@app.post("/api/words", response_model=schemas.SceneWordResponse)
def create_word(word: schemas.SceneWordCreate, db: Session = Depends(get_db)):
    db_word = models.SceneWord(**word.model_dump())
    db.add(db_word)
    db.commit()
    db.refresh(db_word)
    return db_word
@app.get("/api/examples", response_model=List[schemas.ExampleParagraphResponse])
def get_examples(
    scene: str,
    topic: str,
    offset: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)):
    examples = db.query(models.ExampleParagraph).filter(
        models.ExampleParagraph.scene == scene,
        models.ExampleParagraph.topic == topic
    ).offset(offset).limit(limit).all()
    return examples

