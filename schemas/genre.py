from pydantic import BaseModel, ConfigDict


class GenreResponse(BaseModel):
    """Output schema representing an available genre."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
