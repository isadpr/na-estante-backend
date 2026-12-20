# Na Estante — Back-end API

API RESTful desenvolvida em **Python** com **FastAPI**, **SQLAlchemy** e **SQLite** para o MVP **Na Estante**, um aplicativo de registro e acompanhamento de leituras pessoais.

Com o **Na Estante**, o usuário pode cadastrar livros, associá-los a gêneros, marcar favoritos, avaliar (1 a 5 estrelas), escrever resenhas e acompanhar seu histórico de leitura por data e página.

## Arquitetura do Projeto

```text
na-estante/
├── main.py              # Inicialização da aplicação, CORS, lifespan e registro de rotas
├── database.py          # Configuração do SQLite, foreign keys, SessionLocal e seed de gêneros
├── models/              # Modelos ORM (tabelas do banco de dados)
│   ├── base.py
│   ├── genre.py         # Genre + tabela associativa book_genres (N:N)
│   ├── book.py          # Book
│   └── reading_log.py   # ReadingLog (1:N com Book)
├── schemas/             # Schemas Pydantic (validação de entrada e saída)
│   ├── genre.py
│   ├── book.py          # BookCreate, BookUpdate, BookResponse
│   └── reading_log.py   # ReadingLogCreate, ReadingLogResponse
├── routers/             # Rotas organizadas por recurso REST
│   ├── genres.py        # GET /genres/
│   ├── books.py         # POST, GET, GET /{id}, PATCH /{id}, DELETE /{id}
│   └── reading_logs.py  # POST/GET /books/{id}/reading-logs
└── pyproject.toml       # Dependências do projeto gerenciadas pelo uv
```

## Pré-requisitos

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)** instalado no sistema

## Como configurar e rodar localmente

1. Acesse a pasta do projeto back-end:

   ```bash
   cd na-estante
   ```

2. Instale as dependências e crie/atualize o ambiente virtual:

   ```bash
   uv sync
   ```

3. Inicie o servidor de desenvolvimento:

   ```bash
   uv run fastapi dev main.py
   ```

4. Acesse a documentação interativa (Swagger / OpenAPI):

   - `http://127.0.0.1:8000/docs`

## Endpoints da API

### Livros (`/books`)

- `POST /books/` — Cadastra um novo livro com `genre_ids` (`201 Created`).
- `GET /books/` — Lista livros com filtros opcionais: `status`, `favorite`, `genre_id` e `author` (`200 OK`).
- `GET /books/{book_id}` — Busca um livro específico já com seus gêneros (`200 OK` / `404 Not Found`).
- `PATCH /books/{book_id}` — Atualiza parcialmente um livro; enviar `genre_ids` substitui a lista de gêneros (`200 OK` / `404 Not Found`).
- `DELETE /books/{book_id}` — Remove um livro e apaga em cascata suas associações de gêneros e histórico de leitura (`204 No Content` / `404 Not Found`).

### Gêneros (`/genres`)

- `GET /genres/` — Lista os gêneros disponíveis em ordem alfabética (`200 OK`).

### Histórico de Leitura (`/books/{book_id}/reading-logs`)

- `POST /books/{book_id}/reading-logs` — Registra o progresso de leitura com data, página e comentário obrigatório (`201 Created` / `404 Not Found`).
- `GET /books/{book_id}/reading-logs` — Lista o histórico de leitura do livro em ordem de data (`200 OK` / `404 Not Found`).

## Banco de dados e seed inicial

O banco SQLite (`na_estante.db`) é criado automaticamente na primeira execução da API com integridade referencial ativada (`PRAGMA foreign_keys=ON`). A lista fixa de gêneros (`DEFAULT_GENRES` em `database.py`) também é populada automaticamente de forma **idempotente** — reiniciar o servidor nunca duplica registros.
