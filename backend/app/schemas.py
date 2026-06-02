from datetime import datetime

from pydantic import BaseModel, ConfigDict


# ---- Folder ----
class FolderCreate(BaseModel):
    name: str
    parent_id: int | None = None


class FolderUpdate(BaseModel):
    # All optional: rename, re-parent, or both. parent_id=None moves to top level.
    name: str | None = None
    parent_id: int | None = None
    # Distinguish "move to root" (parent_id=null) from "don't touch parent".
    move_parent: bool = False


class FolderSummary(BaseModel):
    """List payload — includes direct map count, omits the maps themselves."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    parent_id: int | None
    map_count: int
    created_at: datetime
    updated_at: datetime


# ---- Mindmap ----
class MapCreate(BaseModel):
    title: str
    data: str = ""  # opaque mind-elixir JSON string


class MapUpdate(BaseModel):
    title: str | None = None
    data: str | None = None
    folder_id: int | None = None  # set to move the map to another folder


class MapSummary(BaseModel):
    """List payload — omits the heavy `data` blob."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    folder_id: int
    title: str
    created_at: datetime
    updated_at: datetime


class MapDetail(MapSummary):
    """Detail payload — includes full `data` JSON."""

    data: str
