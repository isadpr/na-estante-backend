# Na Estante (API)

API REST do **Na Estante**, meu MVP de acompanhamento de leituras pessoais. Ela permite cadastrar livros, associar gêneros, marcar favoritos, registrar nota (1 a 5) e resenha, e manter um diário de leitura por data e página.

Feita em Python com FastAPI, SQLAlchemy e SQLite.

## Estrutura do projeto

- `main.py`: inicialização do FastAPI, CORS, criação do banco no startup e registro das rotas.
- `database.py`: conexão com o SQLite (`na_estante.db`), `PRAGMA foreign_keys=ON` e lista padrão de gêneros (`DEFAULT_GENRES`).
- `models/`: tabelas `books`, `genres`, `book_genres` (N:N) e `reading_logs` (1:N com `books`).
- `schemas/`: modelos Pydantic de entrada e saída.
- `routers/`: rotas separadas em `books.py`, `genres.py` e `reading_logs.py`.
- `pyproject.toml`: dependências gerenciadas pelo `uv`.
- `requirements.txt`: alternativa para instalar as dependências via `pip`.

## Pré-requisitos

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) *(opcional — também é possível usar `venv` + `pip`)*

## Como rodar localmente

1. Clone o repositório e entre na pasta do projeto:

   ```bash
   git clone https://github.com/isadpr/na-estante-backend.git
   cd na-estante-backend
   ```

2. Instale as dependências e suba o servidor local:

   **Com `uv`:**

   ```bash
   uv sync
   uv run fastapi dev main.py
   ```

   **Alternativa com `venv` + `pip`:**

   ```bash
   python -m venv .venv
   ```

   Ative o ambiente virtual:

   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`
   - Linux / macOS: `source .venv/bin/activate`

   Em seguida, instale as dependências e inicie o servidor:

   ```bash
   pip install -r requirements.txt
   fastapi dev main.py
   ```

3. Abra o Swagger para testar as rotas:

   ```text
   http://127.0.0.1:8000/docs
   ```

O banco `na_estante.db` é criado automaticamente na primeira execução, junto com os gêneros padrão. Se o servidor for reiniciado, os gêneros não são duplicados.

## Rotas disponíveis

### Livros (`/books`)

- `POST /books/`: cadastra um livro com `genre_ids` opcionais; `rating` e `review` só são permitidos quando `status` é `completed` (`201 Created` / `404 Not Found` / `422 Unprocessable Content`).
- `GET /books/`: lista os livros; aceita os filtros `status`, `favorite`, `genre_id` e `author` (`200 OK`).
- `GET /books/{book_id}`: retorna um livro específico com seus gêneros (`200 OK` / `404 Not Found`).
- `PATCH /books/{book_id}`: atualiza parcialmente um livro; enviar `genre_ids` substitui os gêneros atuais, `rating` e `review` exigem `status = completed` e mudar de `completed` para outro status limpa esses campos (`200 OK` / `404 Not Found` / `422 Unprocessable Content`).
- `DELETE /books/{book_id}`: remove um livro e, em cascata, seus gêneros vinculados e registros de leitura (`204 No Content` / `404 Not Found`).

### Gêneros (`/genres`)

- `GET /genres/`: lista os gêneros em ordem alfabética (`200 OK`).

### Diário de leitura (`/books/{book_id}/reading-logs`)

- `POST /books/{book_id}/reading-logs`: adiciona um registro com data, página e comentário (`201 Created` / `404 Not Found`).
- `GET /books/{book_id}/reading-logs`: lista os registros do livro ordenados por data (`200 OK` / `404 Not Found`).
