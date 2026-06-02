import json
import xml.etree.ElementTree as ET

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Response,
    UploadFile,
    status,
)
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import require_auth
from ..database import get_db
from ..format.markdown import markdown_to_data
from ..format.opml import data_to_opml, opml_to_data
from ..format.xmind import xmind_to_maps
from ..models import Folder, Mindmap
from ..schemas import MapCreate, MapDetail, MapSummary, MapUpdate

router = APIRouter(tags=["maps"], dependencies=[Depends(require_auth)])


@router.get("/api/folders/{folder_id}/maps", response_model=list[MapSummary])
def list_maps(folder_id: int, db: Session = Depends(get_db)):
    if not db.get(Folder, folder_id):
        raise HTTPException(status_code=404, detail="Folder not found")
    rows = db.scalars(
        select(Mindmap)
        .where(Mindmap.folder_id == folder_id)
        .order_by(Mindmap.updated_at.desc())
    ).all()
    return list(rows)


@router.post(
    "/api/folders/{folder_id}/maps",
    response_model=MapDetail,
    status_code=status.HTTP_201_CREATED,
)
def create_map(
    folder_id: int, body: MapCreate, db: Session = Depends(get_db)
):
    if not db.get(Folder, folder_id):
        raise HTTPException(status_code=404, detail="Folder not found")
    m = Mindmap(folder_id=folder_id, title=body.title.strip() or "Untitled",
                data=body.data)
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


@router.get("/api/maps/{map_id}", response_model=MapDetail)
def get_map(map_id: int, db: Session = Depends(get_db)):
    m = db.get(Mindmap, map_id)
    if not m:
        raise HTTPException(status_code=404, detail="Map not found")
    return m


@router.put("/api/maps/{map_id}", response_model=MapDetail)
def update_map(map_id: int, body: MapUpdate, db: Session = Depends(get_db)):
    m = db.get(Mindmap, map_id)
    if not m:
        raise HTTPException(status_code=404, detail="Map not found")
    if body.title is not None:
        m.title = body.title.strip() or m.title
    if body.data is not None:
        m.data = body.data
    if body.folder_id is not None and body.folder_id != m.folder_id:
        if not db.get(Folder, body.folder_id):
            raise HTTPException(status_code=404, detail="Target folder not found")
        m.folder_id = body.folder_id
    db.commit()  # onupdate bumps updated_at
    db.refresh(m)
    return m


@router.delete("/api/maps/{map_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_map(map_id: int, db: Session = Depends(get_db)):
    m = db.get(Mindmap, map_id)
    if not m:
        raise HTTPException(status_code=404, detail="Map not found")
    db.delete(m)
    db.commit()


# ---- Format conversion ----
@router.post("/api/maps/{map_id}/export/opml")
def export_opml(map_id: int, db: Session = Depends(get_db)):
    m = db.get(Mindmap, map_id)
    if not m:
        raise HTTPException(status_code=404, detail="Map not found")
    try:
        data = json.loads(m.data) if m.data else {"nodeData": {"topic": m.title}}
    except json.JSONDecodeError:
        raise HTTPException(status_code=422, detail="Map data is not valid JSON")
    xml = data_to_opml(data, title=m.title)
    filename = f"{m.title or 'mindmap'}.opml"
    return Response(
        content=xml,
        media_type="text/x-opml",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


class ImportRequest(BaseModel):
    format: str  # "opml" | "markdown"
    content: str
    title: str | None = None


@router.post(
    "/api/folders/{folder_id}/maps/import",
    response_model=MapDetail,
    status_code=status.HTTP_201_CREATED,
)
def import_map(
    folder_id: int, body: ImportRequest, db: Session = Depends(get_db)
):
    if not db.get(Folder, folder_id):
        raise HTTPException(status_code=404, detail="Folder not found")
    fmt = body.format.lower()
    if fmt not in ("opml", "markdown"):
        raise HTTPException(status_code=422, detail="Unknown format")
    try:
        data = (
            opml_to_data(body.content)
            if fmt == "opml"
            else markdown_to_data(body.content)
        )
    except (ValueError, ET.ParseError) as e:
        raise HTTPException(status_code=422, detail=f"Parse failed: {e}")

    title = (body.title or "").strip() or data["nodeData"].get("topic") or "Untitled"
    m = Mindmap(folder_id=folder_id, title=title, data=json.dumps(data, ensure_ascii=False))
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


@router.post(
    "/api/folders/{folder_id}/maps/import-xmind",
    response_model=list[MapDetail],
    status_code=status.HTTP_201_CREATED,
)
def import_xmind(
    folder_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Import a .xmind file — one map per sheet."""
    if not db.get(Folder, folder_id):
        raise HTTPException(status_code=404, detail="Folder not found")
    raw = file.file.read()
    try:
        sheets = xmind_to_maps(raw)
    except (ValueError, ET.ParseError) as e:
        raise HTTPException(status_code=422, detail=f"Parse failed: {e}")

    created: list[Mindmap] = []
    for title, data in sheets:
        m = Mindmap(
            folder_id=folder_id,
            title=title or "Untitled",
            data=json.dumps(data, ensure_ascii=False),
        )
        db.add(m)
        created.append(m)
    db.commit()
    for m in created:
        db.refresh(m)
    return created
