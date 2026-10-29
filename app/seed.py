from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import FileObject, Share, User
from app.security import hash_password
from app.storage import new_storage_name, write_bytes_sync


DEMO_USERS = [
    {
        "username": "admin",
        "email": "admin@sharebox.local",
        "password": "AdminDemo!2026",
        "role": "admin",
    },
    {
        "username": "alice",
        "email": "alice@sharebox.local",
        "password": "AliceDemo!2026",
        "role": "user",
    },
    {
        "username": "bob",
        "email": "bob@sharebox.local",
        "password": "BobDemo!2026",
        "role": "user",
    },
]


def _create_demo_file(db: Session, owner: User, filename: str, body: str) -> FileObject:
    storage_name = new_storage_name(filename)
    data = body.encode("utf-8")
    write_bytes_sync(storage_name, data)
    file_obj = FileObject(
        owner_id=owner.id,
        original_name=filename,
        storage_name=storage_name,
        content_type="text/plain; charset=utf-8",
        size_bytes=len(data),
    )
    db.add(file_obj)
    db.flush()
    return file_obj


def seed_if_empty(db: Session) -> None:
    existing = db.scalar(select(User.id).limit(1))
    if existing is not None:
        return

    users: dict[str, User] = {}
    for entry in DEMO_USERS:
        user = User(
            username=entry["username"],
            email=entry["email"],
            password_hash=hash_password(entry["password"]),
            role=entry["role"],
        )
        db.add(user)
        db.flush()
        users[entry["username"]] = user

    alice = users["alice"]
    bob = users["bob"]

    roadmap = _create_demo_file(
        db,
        alice,
        "product-roadmap.txt",
        "ShareBox Q1 roadmap\n"
        "- Harden share permissions\n"
        "- Add activity timeline\n"
        "- Improve upload feedback\n",
    )
    _create_demo_file(
        db,
        alice,
        "private-notes.txt",
        "Alice private notes — not shared with anyone.\n",
    )
    _create_demo_file(
        db,
        bob,
        "meeting-notes.txt",
        "Standup notes from Bob.\n- Ship seed data\n- Verify download ACLs\n",
    )

    db.add(
        Share(
            file_id=roadmap.id,
            shared_by=alice.id,
            shared_with=bob.id,
        )
    )
    db.commit()


def ensure_data_dir(database_url: str) -> None:
    if database_url.startswith("sqlite:///"):
        raw = database_url.removeprefix("sqlite:///")
        path = Path(raw)
        if path.parent and str(path.parent) not in {".", ""}:
            path.parent.mkdir(parents=True, exist_ok=True)
