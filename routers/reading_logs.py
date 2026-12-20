from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.book import Book
from models.reading_log import ReadingLog
from schemas.reading_log import ReadingLogCreate, ReadingLogResponse

router = APIRouter(prefix="/books", tags=["Reading Logs"])


@router.post(
    "/{book_id}/reading-logs",
    response_model=ReadingLogResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a reading log",
    description="Creates a new reading progress entry for the specified book.",
    responses={
        status.HTTP_201_CREATED: {
            "description": "Reading log created successfully."
        },
        status.HTTP_404_NOT_FOUND: {"description": "Book not found."},
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"description": "Invalid payload."},
    },
)
def create_reading_log(
    book_id: int, payload: ReadingLogCreate, db: Session = Depends(get_db)
) -> ReadingLog:
    book = db.query(Book).filter(Book.id == book_id).first()
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found.",
        )

    log = ReadingLog(book_id=book_id, **payload.model_dump())
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


@router.get(
    "/{book_id}/reading-logs",
    response_model=list[ReadingLogResponse],
    status_code=status.HTTP_200_OK,
    summary="List reading logs",
    description="Lists all reading progress entries for a book ordered by date.",
    responses={
        status.HTTP_200_OK: {
            "description": "Reading logs returned successfully."
        },
        status.HTTP_404_NOT_FOUND: {"description": "Book not found."},
    },
)
def list_reading_logs(
    book_id: int, db: Session = Depends(get_db)
) -> list[ReadingLog]:
    book = db.query(Book).filter(Book.id == book_id).first()
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found.",
        )

    return (
        db.query(ReadingLog)
        .filter(ReadingLog.book_id == book_id)
        .order_by(ReadingLog.date.asc(), ReadingLog.id.asc())
        .all()
    )
