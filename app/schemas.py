from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class WordCreate(BaseModel):
    word: str


class WordUpdate(BaseModel):
    phonetic: Optional[str] = None
    part_of_speech: Optional[str] = None
    chinese_meaning: Optional[str] = None
    example_sentence: Optional[str] = None
    example_translation: Optional[str] = None
    source_name: Optional[str] = None
    source_url: Optional[str] = None
    tags: Optional[str] = None


class WordOut(BaseModel):
    id: int
    word: str
    phonetic: Optional[str] = None
    part_of_speech: Optional[str] = None
    chinese_meaning: Optional[str] = None
    example_sentence: Optional[str] = None
    example_translation: Optional[str] = None
    source_name: Optional[str] = None
    source_url: Optional[str] = None
    synonyms: Optional[str] = None
    antonyms: Optional[str] = None
    collocations: Optional[str] = None
    tags: Optional[str] = None
    review_count: int
    created_at: datetime
    last_reviewed: Optional[datetime] = None

    class Config:
        from_attributes = True
