import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReadingLogCreate(BaseModel):
    """Request schema for creating a reading log entry."""

    date: datetime.date = Field(
        default_factory=datetime.date.today, examples=["2026-12-18"]
    )
    page: int = Field(..., ge=0, description="Current page (minimum 0).", examples=[42])
    comment: str = Field(
        ..., min_length=1, max_length=500, examples=["Great chapter!"]
    )


class ReadingLogResponse(BaseModel):
    """Response schema representing a reading log entry."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    book_id: int
    date: datetime.date
    page: int
    comment: str
