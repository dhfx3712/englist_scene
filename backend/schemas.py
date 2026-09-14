from pydantic import BaseModel
from datetime import datetime

class SceneWordBase(BaseModel):
    scene: str
    topic: str
    word: str
    pos: str | None = None
    explain: str | None = None
    collocation: str | None = None

class SceneWordCreate(SceneWordBase):
    pass

class SceneWordResponse(SceneWordBase):
    id: int
    create_time: datetime

    class Config:
        from_attributes = True

class ExampleParagraphBase(BaseModel):
    scene: str
    topic: str
    example: str

class ExampleParagraphResponse(ExampleParagraphBase):
    id: int
    create_date: datetime

    class Config:
        from_attributes = True

class ExampleTaskResponse(BaseModel):
    """AI例句异步任务响应/查询结果"""
    task_id: str
    status: str  # pending / done / failed
    scene: str | None = None
    topic: str | None = None
    result: dict | None = None
    error: str | None = None
