from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.deps import get_current_user, require_user
from app.models import FileObject, Share, User
from app import permissions as perms
from app.storage import delete_stored_file, new_storage_name, save_upload, storage_path

router = APIRouter(tags=["files"])
templates = Jinja2Templates(directory="app/templates")
settings = get_settings()


def _flash_redirect(request: Request, message: str, kind: str = "ok") -> RedirectResponse:
    request.session["flash"] = {"message": message, "kind": kind}
    return RedirectResponse(url="/", status_code=303)


def _pop_flash(request: Request) -> dict | None:
    return request.session.pop("flash", None)


@router.get("/", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_current_user),
):
    if user is None:
        return RedirectResponse(url="/login", status_code=303)

    owned = perms.user_owned_files(db, user)
    shared_rows = perms.files_shared_with_user(db, user)
    share_map = {f.id: perms.shared_recipient_names(db, f.id) for f in owned}
    admin_users = perms.list_all_users(db) if perms.is_admin(user) else []

    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "title": "Your files",
            "user": user,
            "owned_files": owned,
            "shared_files": shared_rows,
            "share_map": share_map,
            "admin_users": admin_users,
            "flash": _pop_flash(request),
            "max_upload_mb": settings.max_upload_bytes // (1024 * 1024),
        },
    )


@router.post("/files")
async def upload_file(
    request: Request,
    upload: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    filename = (upload.filename or "").strip()
    if not filename:
        return _flash_redirect(request, "Choose a file to upload.", "error")

    data = await upload.read()
    if not data:
        return _flash_redirect(request, "Empty files are not allowed.", "error")
    if len(data) > settings.max_upload_bytes:
        return _flash_redirect(
            request,
            f"File exceeds the {settings.max_upload_bytes // (1024 * 1024)} MB limit.",
            "error",
        )

    storage_name = new_storage_name(filename)
    await save_upload(storage_name, data)

    file_obj = FileObject(
        owner_id=user.id,
        original_name=filename[:255],
        storage_name=storage_name,
        content_type=upload.content_type or "application/octet-stream",
        size_bytes=len(data),
    )
    db.add(file_obj)
    db.commit()
    return _flash_redirect(request, f"Uploaded “{filename}”.")


@router.get("/files/{file_id}/download")
async def download_file(
    file_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    file_obj = perms.get_file_or_none(db, file_id)
    if file_obj is None:
        raise HTTPException(status_code=404, detail="File not found")
    if not perms.can_download_file(db, user, file_obj):
        raise HTTPException(status_code=403, detail="You do not have access to this file")

    path = storage_path(file_obj.storage_name)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Stored file missing")

    return FileResponse(
        path=path,
        filename=file_obj.original_name,
        media_type=file_obj.content_type,
    )


@router.post("/files/{file_id}/share")
async def share_file(
    request: Request,
    file_id: int,
    recipient: str = Form(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    file_obj = perms.get_file_or_none(db, file_id)
    if file_obj is None:
        return _flash_redirect(request, "File not found.", "error")
    if file_obj.owner_id != user.id:
        return _flash_redirect(request, "Only the owner can share this file.", "error")

    username = recipient.strip()
    target = perms.find_user_by_username(db, username)
    if target is None:
        return _flash_redirect(request, f"No user named “{username}”.", "error")
    if target.id == user.id:
        return _flash_redirect(request, "You already own this file.", "error")
    if perms.already_shared(db, file_obj.id, target.id):
        return _flash_redirect(request, f"Already shared with {target.username}.", "error")

    db.add(
        Share(
            file_id=file_obj.id,
            shared_by=user.id,
            shared_with=target.id,
        )
    )
    db.commit()
    return _flash_redirect(request, f"Shared “{file_obj.original_name}” with {target.username}.")


@router.post("/files/{file_id}/delete")
async def delete_file(
    request: Request,
    file_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    file_obj = perms.get_file_or_none(db, file_id)
    if file_obj is None:
        return _flash_redirect(request, "File not found.", "error")
    if not perms.can_manage_file(user, file_obj):
        return _flash_redirect(request, "You cannot delete this file.", "error")

    name = file_obj.original_name
    storage_name = file_obj.storage_name
    db.delete(file_obj)
    db.commit()
    delete_stored_file(storage_name)
    return _flash_redirect(request, f"Deleted “{name}”.")
