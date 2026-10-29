from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import FileObject, Share, User


def is_admin(user: User) -> bool:
    return user.role == "admin"


def can_manage_file(user: User, file_obj: FileObject) -> bool:
    return file_obj.owner_id == user.id or is_admin(user)


def can_download_file(db: Session, user: User, file_obj: FileObject) -> bool:
    if file_obj.owner_id == user.id or is_admin(user):
        return True
    share = db.scalar(
        select(Share).where(Share.file_id == file_obj.id, Share.shared_with == user.id)
    )
    return share is not None


def user_owned_files(db: Session, user: User) -> list[FileObject]:
    return list(
        db.scalars(
            select(FileObject)
            .where(FileObject.owner_id == user.id)
            .order_by(FileObject.created_at.desc())
        ).all()
    )


def files_shared_with_user(db: Session, user: User) -> list[tuple[FileObject, User]]:
    rows = db.execute(
        select(FileObject, User)
        .join(Share, Share.file_id == FileObject.id)
        .join(User, User.id == FileObject.owner_id)
        .where(Share.shared_with == user.id)
        .order_by(Share.created_at.desc())
    ).all()
    return [(file_obj, owner) for file_obj, owner in rows]


def find_user_by_username(db: Session, username: str) -> User | None:
    return db.scalar(select(User).where(User.username == username))


def get_file_or_none(db: Session, file_id: int) -> FileObject | None:
    return db.get(FileObject, file_id)


def list_all_users(db: Session) -> list[User]:
    return list(db.scalars(select(User).order_by(User.created_at.asc())).all())


def already_shared(db: Session, file_id: int, recipient_id: int) -> bool:
    return (
        db.scalar(
            select(Share).where(
                Share.file_id == file_id,
                Share.shared_with == recipient_id,
            )
        )
        is not None
    )


def shared_recipient_names(db: Session, file_id: int) -> list[str]:
    return list(
        db.scalars(
            select(User.username)
            .join(Share, Share.shared_with == User.id)
            .where(Share.file_id == file_id)
            .order_by(User.username.asc())
        ).all()
    )
