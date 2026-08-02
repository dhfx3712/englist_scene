from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from .database import Base

class SceneWord(Base):
    __tablename__ = "scene_word"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    scene = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    word = Column(String, nullable=False)
    pos = Column(String, nullable=True)
    explain = Column(String, nullable=True)
    collocation = Column(String, nullable=True)
    create_time = Column(DateTime(timezone=True), server_default=func.now())

class ExampleParagraph(Base):
    __tablename__ = "example_paragraph"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    scene = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    example = Column(String, nullable=False)
    create_date = Column(DateTime(timezone=True), server_default=func.now())
