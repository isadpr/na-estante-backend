from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from database import get_db
from models.genre import Genre
from schemas.genre import GenreResponse

router = APIRouter(prefix="/genres", tags=["Genres"])


@router.get(
    "/",
    response_model=list[GenreResponse],
    status_code=status.HTTP_200_OK,
    summary="List available genres",
    description=(
        "Returns the fixed list of genres seeded on startup, ordered alphabetically, "
        "so clients can choose valid `genre_ids` when creating or updating a book."
    ),
    responses={
        status.HTTP_200_OK: {"description": "List of genres returned successfully."},
    },
)
def list_genres(db: Session = Depends(get_db)) -> list[Genre]:
    return db.query(Genre).order_by(Genre.name.asc()).all()
