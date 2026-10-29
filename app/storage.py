from __future__ import annotations

import uuid
from pathlib import Path

import aiofiles

from app.config import get_settings


def ensure_storage_dir() -> Path:
    settings = get_settings()
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    return settings.storage_dir


def new_storage_name(original_name: str) -> str:
    suffix = Path(original_name).suffix[:32]
    return f"{uuid.uuid4().hex}{suffix}"


def storage_path(storage_name: str) -> Path:
    return ensure_storage_dir() / storage_name


async def save_upload(storage_name: str, data: bytes) -> None:
    path = storage_path(storage_name)
    async with aiofiles.open(path, "wb") as handle:
        await handle.write(data)


def write_bytes_sync(storage_name: str, data: bytes) -> Path:
    path = storage_path(storage_name)
    path.write_bytes(data)
    return path


def delete_stored_file(storage_name: str) -> None:
    path = storage_path(storage_name)
    if path.exists():
        path.unlink()
