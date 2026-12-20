from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, selectinload

from database import get_db
from models.book import Book
from models.genre import Genre
from schemas.book import BookCreate, BookResponse, BookStatus, BookUpdate

router = APIRouter(prefix="/books", tags=["Books"])


def _resolve_genres(db: Session, genre_ids: list[int]) -> list[Genre]:
    """Fetch and validate genre IDs, deduplicating while preserving order."""
    unique_ids = list(dict.fromkeys(genre_ids))
    if not unique_ids:
        return []

    genres = db.query(Genre).filter(Genre.id.in_(unique_ids)).all()
    found_ids = {genre.id for genre in genres}
    missing_ids = [gid for gid in unique_ids if gid not in found_ids]

    if missing_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Genres not found: {sorted(missing_ids)}",
        )

    return genres


@router.post(
    "/",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a book",
    description=(
        "Registers a book with name, author, rating (1-5), review, "
        "status, favorite flag, and an optional list of `genre_ids`."
    ),
    responses={
        status.HTTP_201_CREATED: {"description": "Book created successfully."},
        status.HTTP_404_NOT_FOUND: {
            "description": "One or more `genre_ids` were not found."
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "description": (
                "Invalid payload (e.g., missing `name`, `rating` out of 1-5, "
                "or `rating`/`review` sent when `status` is not `completed`)."
            )
        },
    },
)
def create_book(payload: BookCreate, db: Session = Depends(get_db)) -> Book:
    data = payload.model_dump()
    genre_ids = data.pop("genre_ids")
    data["status"] = payload.status.value

    genres = _resolve_genres(db, genre_ids)

    book = Book(**data, genres=genres)
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@router.get(
    "/",
    response_model=list[BookResponse],
    status_code=status.HTTP_200_OK,
    summary="List books",
    description=(
        "Lists all registered books with their genres. Supports optional "
        "filters by `status`, `favorite`, `genre_id`, and `author`."
    ),
    responses={
        status.HTTP_200_OK: {"description": "List of books returned successfully."},
    },
)
def list_books(
    book_status: Optional[BookStatus] = Query(
        default=None,
        alias="status",
        description="Filter by status (want_to_read, reading, completed).",
    ),
    favorite: Optional[bool] = Query(
        default=None,
        description="Filter by favorite books (true or false).",
    ),
    genre_id: Optional[int] = Query(
        default=None,
        description="Filter by genre ID.",
    ),
    author: Optional[str] = Query(
        default=None,
        description="Case-insensitive partial match on author name.",
    ),
    db: Session = Depends(get_db),
) -> list[Book]:
    query = db.query(Book).options(selectinload(Book.genres))

    if book_status is not None:
        query = query.filter(Book.status == book_status.value)

    if favorite is not None:
        query = query.filter(Book.favorite == favorite)

    if genre_id is not None:
        query = query.join(Book.genres).filter(Genre.id == genre_id)

    if author:
        query = query.filter(Book.author.ilike(f"%{author.strip()}%"))

    return query.order_by(Book.id.desc()).all()


@router.get(
    "/{book_id}",
    response_model=BookResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a book by ID",
    description="Returns a single book along with its associated genres.",
    responses={
        status.HTTP_200_OK: {"description": "Book found."},
        status.HTTP_404_NOT_FOUND: {"description": "Book not found."},
    },
)
def get_book(book_id: int, db: Session = Depends(get_db)) -> Book:
    book = (
        db.query(Book)
        .options(selectinload(Book.genres))
        .filter(Book.id == book_id)
        .first()
    )
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found.",
        )
    return book


@router.patch(
    "/{book_id}",
    response_model=BookResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a book",
    description=(
        "Partially updates an existing book. Passing `genre_ids` replaces "
        "its genre associations. Rating and review are only allowed when the "
        "resulting status is `completed`; changing from `completed` to another "
        "status clears `rating` and `review`."
    ),
    responses={
        status.HTTP_200_OK: {"description": "Book updated successfully."},
        status.HTTP_404_NOT_FOUND: {
            "description": "Book or one or more `genre_ids` not found."
        },
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "description": (
                "Invalid payload (including sending `rating`/`review` when the "
                "resulting status is not `completed`)."
            )
        },
    },
)
def update_book(
    book_id: int, payload: BookUpdate, db: Session = Depends(get_db)
) -> Book:
    book = db.query(Book).filter(Book.id == book_id).first()
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found.",
        )

    updates = payload.model_dump(exclude_unset=True)

    if "status" in updates:
        if updates["status"] is None:
            updates.pop("status")
        else:
            updates["status"] = updates["status"].value

    final_status = updates.get("status", book.status)
    sending_rating = "rating" in updates and updates["rating"] is not None
    sending_review = (
        "review" in updates
        and updates["review"] is not None
        and updates["review"].strip() != ""
    )

    if final_status != BookStatus.COMPLETED.value:
        if sending_rating or sending_review:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Rating and review are only allowed when status is 'completed'.",
            )
        updates["rating"] = None
        updates["review"] = None

    if "genre_ids" in updates:
        genre_ids = updates.pop("genre_ids")
        if genre_ids is not None:
            book.genres = _resolve_genres(db, genre_ids)

    for field, value in updates.items():
        setattr(book, field, value)

    db.commit()
    db.refresh(book)
    return book


@router.delete(
    "/{book_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a book",
    description="Deletes a book along with its genre links and reading logs.",
    responses={
        status.HTTP_204_NO_CONTENT: {"description": "Book deleted successfully."},
        status.HTTP_404_NOT_FOUND: {"description": "Book not found."},
    },
)
def delete_book(book_id: int, db: Session = Depends(get_db)) -> None:
    book = db.query(Book).filter(Book.id == book_id).first()
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found.",
        )

    db.delete(book)
    db.commit()
    return None
