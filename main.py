from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db
from routers import books, genres, reading_logs

tags_metadata = [
    {
        "name": "Books",
        "description": "Create, list with filters, fetch, update, and delete books.",
    },
    {
        "name": "Genres",
        "description": "Fixed list of literary genres available for books (N:N).",
    },
    {
        "name": "Reading Logs",
        "description": "Reading progress entries (date, page, and comment) per book (1:N).",
    },
]


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database tables and seed default genres on startup."""
    init_db()
    yield


app = FastAPI(
    title="Na Estante API",
    description=(
        "RESTful API for **Na Estante**, a personal reading tracker where users "
        "register books with genres, rate them (1-5 stars), write reviews, and "
        "track reading progress by date and page."
    ),
    version="1.0.0",
    openapi_tags=tags_metadata,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(books.router)
app.include_router(genres.router)
app.include_router(reading_logs.router)
