# ShareBox

Private file sharing for small teams. Upload files, keep them yours by default, and share them with other users by username.

Built with **Python**, **FastAPI**, **SQLite**, and **Docker**.

CS-303 project repository: [RubinNu/CS-303-ShareBox](https://github.com/RubinNu/CS-303-ShareBox)

## How to run

### Option A — Docker (recommended, one command)

**Requirements:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) running.

```bash
git clone https://github.com/RubinNu/CS-303-ShareBox.git
cd CS-303-ShareBox
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000).

That single command builds the image, starts the app, initializes the database, and loads demo accounts plus sample files.

Stop with `Ctrl+C`, or in another terminal: `docker compose down`.

### Option B — Local Python (no Docker)

**Requirements:** Python 3.11+ recommended.

```bash
git clone https://github.com/RubinNu/CS-303-ShareBox.git
cd CS-303-ShareBox
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

macOS / Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

### Demo accounts

| Role  | Username | Password       |
|-------|----------|----------------|
| Admin | `admin`  | `AdminDemo!2026` |
| User  | `alice`  | `AliceDemo!2026` |
| User  | `bob`    | `BobDemo!2026`   |

Seed data includes Alice’s private notes, a roadmap she shared with Bob, and a file owned by Bob.

## What you can do

- Register and sign in
- Upload files (10 MB limit by default)
- Download files you own or that were shared with you
- Share a file with another user by username
- Delete files you own (admins can delete any file)
- Admins see the account directory on the home page

## HTTP endpoints

Exactly **10** `method × path` pairs:

| Method | Path | Purpose |
|--------|------|---------|
| `GET` | `/register` | Registration form |
| `POST` | `/register` | Create account |
| `GET` | `/login` | Sign-in form |
| `POST` | `/login` | Authenticate |
| `POST` | `/logout` | End session |
| `GET` | `/` | Dashboard (owned files, shared files, admin directory) |
| `POST` | `/files` | Upload |
| `GET` | `/files/{file_id}/download` | Download if authorized |
| `POST` | `/files/{file_id}/share` | Share with a username |
| `POST` | `/files/{file_id}/delete` | Delete if authorized |

Optional environment variables are documented in `.env.example`.

## Project layout

```
app/
  main.py           # App factory, middleware, lifespan
  config.py         # Settings
  database.py       # SQLAlchemy engine / sessions
  models.py         # User, FileObject, Share
  security.py       # Password hashing
  permissions.py    # Authorization helpers
  storage.py        # Local file storage
  seed.py           # Demo accounts and files
  routers/          # Auth + file routes
  templates/        # Jinja2 pages
  static/           # CSS
compose.yaml
Dockerfile
requirements.txt
PROVENANCE.md
```

## Access rules

- Private files are invisible to other users unless shared
- Only the owner can share a file
- Owner, authorized recipient, or admin can download
- Owner or admin can delete
- Changing a file ID in the URL does not bypass authorization checks

## Notes for CS-303

- Language: Python (FastAPI + Jinja2)
- Dependencies are pinned in `requirements.txt`
- Starts with one command in a container: `docker compose up --build`
- Pre-seeded accounts and demo files are created on first boot
- Code provenance is documented in `PROVENANCE.md`
