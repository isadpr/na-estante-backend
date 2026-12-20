from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from schemas.genre import GenreResponse


class BookStatus(str, Enum):
    """Valid reading statuses for a book."""

    WANT_TO_READ = "want_to_read"
    READING = "reading"
    COMPLETED = "completed"


class BookCreate(BaseModel):
    """Request schema for creating a book."""

    name: str = Field(..., min_length=1, max_length=150, examples=["Dune"])
    author: Optional[str] = Field(
        default=None, max_length=120, examples=["Frank Herbert"]
    )
    rating: Optional[int] = Field(
        default=None,
        ge=1,
        le=5,
        description="Optional rating from 1 to 5 stars.",
        examples=[5],
    )
    review: Optional[str] = Field(
        default=None,
        examples=["A landmark science fiction novel."],
    )
    status: BookStatus = Field(
        default=BookStatus.WANT_TO_READ,
        examples=[BookStatus.COMPLETED],
    )
    favorite: bool = Field(default=False, examples=[True])
    genre_ids: list[int] = Field(
        default_factory=list,
        description="List of genre IDs returned by GET /genres/.",
        examples=[[1, 2]],
    )

    @model_validator(mode="after")
    def validate_rating_and_review_require_completed(self) -> "BookCreate":
        has_rating = self.rating is not None
        has_review = bool(self.review and self.review.strip())
        if self.status != BookStatus.COMPLETED:
            if has_rating or has_review:
                raise ValueError(
                    "Rating and review are only allowed when status is 'completed'."
                )
            self.review = None
        return self


class BookResponse(BaseModel):
    """Response schema representing a book and its genres."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    author: Optional[str]
    rating: Optional[int]
    review: Optional[str]
    status: BookStatus
    favorite: bool
    genres: list[GenreResponse] = []


class BookUpdate(BaseModel):
    """Request schema for partially updating a book."""

    name: Optional[str] = Field(None, min_length=1, max_length=150, examples=["Dune"])
    author: Optional[str] = Field(None, max_length=120, examples=["Frank Herbert"])
    rating: Optional[int] = Field(
        None,
        ge=1,
        le=5,
        description="Optional rating from 1 to 5 stars.",
        examples=[5],
    )
    review: Optional[str] = Field(
        None, examples=["A landmark science fiction novel."]
    )
    status: Optional[BookStatus] = Field(None, examples=[BookStatus.COMPLETED])
    favorite: Optional[bool] = Field(None, examples=[True])
    genre_ids: Optional[list[int]] = Field(
        None,
        description="List of genre IDs returned by GET /genres/.",
        examples=[[1, 2]],
    )
