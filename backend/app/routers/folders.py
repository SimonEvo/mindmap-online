from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..auth import require_auth
from ..database import get_db
from ..models import Folder, Mindmap
from ..schemas import FolderCreate, FolderSummary, FolderUpdate

router = APIRouter(
    prefix="/api/folders", tags=["folders"], dependencies=[Depends(require_auth)]
)


def _to_summary(folder: Folder, map_count: int) -> FolderSummary:
    return FolderSummary(
        id=folder.id,
        name=folder.name,
        parent_id=folder.parent_id,
        map_count=map_count,
        created_at=folder.created_at,
        updated_at=folder.updated_at,
    )


def _is_descendant(db: Session, folder_id: int, maybe_ancestor_id: int) -> bool:
    """True if folder_id is maybe_ancestor_id or below it (would form a cycle)."""
    cur: int | None = folder_id
    seen: set[int] = set()
    while cur is not None:
        if cur == maybe_ancestor_id:
            return True
        if cur in seen:  # defensive against pre-existing bad data
            break
        seen.add(cur)
        cur = db.scalar(select(Folder.parent_id).where(Folder.id == cur))
    return False


@router.get("", response_model=list[FolderSummary])
def list_folders(db: Session = Depends(get_db)):
    """Flat list of all folders (with parent_id); frontend builds the tree."""
    rows = db.execute(
        select(Folder, func.count(Mindmap.id))
        .outerjoin(Mindmap, Mindmap.folder_id == Folder.id)
        .group_by(Folder.id)
        .order_by(Folder.name)
    ).all()
    return [_to_summary(folder, count) for folder, count in rows]


@router.post("", response_model=FolderSummary, status_code=status.HTTP_201_CREATED)
def create_folder(body: FolderCreate, db: Session = Depends(get_db)):
    name = body.name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Name required")
    if body.parent_id is not None and not db.get(Folder, body.parent_id):
        raise HTTPException(status_code=404, detail="Parent folder not found")
    # Names must be unique among siblings (same parent), not globally.
    clash = db.scalar(
        select(Folder).where(
            Folder.name == name, Folder.parent_id == body.parent_id
        )
    )
    if clash:
        raise HTTPException(status_code=409, detail="同级已有同名文件夹")
    folder = Folder(name=name, parent_id=body.parent_id)
    db.add(folder)
    db.commit()
    db.refresh(folder)
    return _to_summary(folder, 0)


@router.patch("/{folder_id}", response_model=FolderSummary)
def update_folder(
    folder_id: int, body: FolderUpdate, db: Session = Depends(get_db)
):
    folder = db.get(Folder, folder_id)
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    if body.name is not None:
        name = body.name.strip()
        if not name:
            raise HTTPException(status_code=422, detail="Name required")
        folder.name = name

    if body.move_parent:
        new_parent = body.parent_id
        if new_parent is not None:
            target = db.get(Folder, new_parent)
            if not target:
                raise HTTPException(status_code=404, detail="Target folder not found")
            # Can't move a folder into itself or one of its own descendants.
            if _is_descendant(db, new_parent, folder_id):
                raise HTTPException(
                    status_code=409, detail="不能移动到自己或自己的子文件夹下"
                )
        folder.parent_id = new_parent

    db.commit()
    db.refresh(folder)
    count = db.scalar(
        select(func.count(Mindmap.id)).where(Mindmap.folder_id == folder_id)
    )
    return _to_summary(folder, count or 0)


@router.delete("/{folder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_folder(folder_id: int, db: Session = Depends(get_db)):
    folder = db.get(Folder, folder_id)
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")
    db.delete(folder)  # cascade removes child maps
    db.commit()
