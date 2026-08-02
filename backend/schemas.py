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
