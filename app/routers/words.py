from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from .. import models, schemas
from ..database import get_db
from ..agents.example_search_agent import find_example
from ..agents.tutor_agent import generate_tutor_info

router = APIRouter(prefix="/words", tags=["words"])


def _create_word(payload: schemas.WordCreate, db: Session) -> models.Word:
    normalized = payload.word.strip().lower()
    existing = db.query(models.Word).filter(models.Word.word == normalized).first()
    if existing:
        raise HTTPException(400, f"'{normalized}' is already in your vocabulary")

    # Run both required agents
    tutor_info = generate_tutor_info(normalized)
    example_info = find_example(normalized)

    word = models.Word(
        word=normalized,
        phonetic=tutor_info.get("phonetic"),
        part_of_speech=tutor_info.get("part_of_speech"),
        chinese_meaning=tutor_info.get("chinese_meaning"),
        collocations=tutor_info.get("collocations"),
        synonyms=tutor_info.get("synonyms"),
        antonyms=tutor_info.get("antonyms"),
        example_sentence=example_info.get("example_sentence"),
        example_translation=example_info.get("translation_zh"),
        source_name=example_info.get("source_name"),
        source_url=example_info.get("source_url"),
    )
    db.add(word)
    db.commit()
    db.refresh(word)
    return word


@router.post("", response_model=schemas.WordOut)
def add_word(payload: schemas.WordCreate, db: Session = Depends(get_db)):
    return _create_word(payload, db)


@router.get("", response_model=List[schemas.WordOut])
def list_words(q: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(models.Word)
    if q:
        query = query.filter(models.Word.word.contains(q.strip().lower()))
    return query.order_by(models.Word.created_at.desc()).all()


@router.get("/{word}", response_model=schemas.WordOut)
def get_word(word: str, db: Session = Depends(get_db)):
    w = db.query(models.Word).filter(models.Word.word == word.strip().lower()).first()
    if not w:
        raise HTTPException(404, "Word not found")
    return w


@router.put("/{word}", response_model=schemas.WordOut)
def update_word(word: str, payload: schemas.WordUpdate, db: Session = Depends(get_db)):
    w = db.query(models.Word).filter(models.Word.word == word.strip().lower()).first()
    if not w:
        raise HTTPException(404, "Word not found")
    for field, value in payload.dict(exclude_unset=True).items():
        setattr(w, field, value)
    db.commit()
    db.refresh(w)
    return w


@router.delete("/{word}")
def delete_word(word: str, db: Session = Depends(get_db)):
    w = db.query(models.Word).filter(models.Word.word == word.strip().lower()).first()
    if not w:
        raise HTTPException(404, "Word not found")
    db.delete(w)
    db.commit()
    return {"deleted": w.word}


@router.post("/{word}/review", response_model=schemas.WordOut)
def mark_reviewed(word: str, db: Session = Depends(get_db)):
    w = db.query(models.Word).filter(models.Word.word == word.strip().lower()).first()
    if not w:
        raise HTTPException(404, "Word not found")
    w.review_count += 1
    w.last_reviewed = datetime.utcnow()
    db.commit()
    db.refresh(w)
    return w
