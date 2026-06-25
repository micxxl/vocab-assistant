from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from .database import Base


class Word(Base):
    __tablename__ = "words"

    id = Column(Integer, primary_key=True, index=True)
    word = Column(String(100), unique=True, index=True, nullable=False)
    phonetic = Column(String(100), nullable=True)
    part_of_speech = Column(String(50), nullable=True)
    chinese_meaning = Column(Text, nullable=True)
    example_sentence = Column(Text, nullable=True)
    example_translation = Column(Text, nullable=True)
    source_name = Column(String(200), nullable=True)
    source_url = Column(Text, nullable=True)
    synonyms = Column(Text, nullable=True)
    antonyms = Column(Text, nullable=True)
    collocations = Column(Text, nullable=True)
    tags = Column(String(200), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    review_count = Column(Integer, default=0)
    last_reviewed = Column(DateTime, nullable=True)
