from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..llm.dialogue_chain import generate_english_dialogue
from ..database import get_db
from .. import models

router = APIRouter(prefix="/api/dialogue", tags=["dialogue"])


class DialogueRequest(BaseModel):
    scene: str
    topic: str
    user_require: str = ""


class DialogueResponse(BaseModel):
    dialogue: str


@router.post("/create", response_model=DialogueResponse)
async def create_dialogue(req: DialogueRequest, db: Session = Depends(get_db)):
    # 从SQLite查询该主题词汇列表
    words = db.query(models.SceneWord).filter(
        models.SceneWord.scene == req.scene,
        models.SceneWord.topic == req.topic
    ).limit(20).all()
    
    word_list = [word.word for word in words]
    
    result = await generate_english_dialogue(
        scene=req.scene,
        topic=req.topic,
        word_list=word_list,
        user_require=req.user_require
    )
    return {"dialogue": result}
