# Provenance

## Origin

ShareBox was created for **CS-303 Software Vulnerabilities** as the individual project application used from the kickoff milestone onward.

It is **not** the lecture demo application. The product idea (private file upload + username-based sharing + admin directory) was specified by the student and implemented with AI assistance.

## How it was built

- **Author:** project student (repository owner)
- **Assistance:** Cursor AI agent used to scaffold the FastAPI application, templates, Docker setup, and seed data
- **Review:** student is responsible for understanding, running, and maintaining the code for the rest of the semester

## Third-party components

Pinned Python packages are listed in `requirements.txt`, including:

- FastAPI / Starlette / Uvicorn — HTTP server and routing
- SQLAlchemy — ORM and SQLite persistence
- bcrypt — password hashing
- Jinja2 — HTML templates
- python-multipart / aiofiles — uploads and file I/O

Fonts loaded from Google Fonts (Syne, Manrope) for the UI.

## Intentionally out of scope for kickoff

- Public anonymous share links
- Cloud object storage
- Mobile clients
- Password reset flows
- Separate JSON API layer

## Runtime artifacts (not source)

These are generated at runtime and are not part of the authored source:

- SQLite database under `data/`
- Uploaded file bytes under `storage/`
