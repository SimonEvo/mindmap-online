# Todo — mindmap-online

Status: [ ] todo · [~] in progress · [x] done

## Phase 1 — Backend

### [x] T1 Backend skeleton
FastAPI app, SQLAlchemy + SQLite engine, `Folder` + `Mindmap` models, config
via env, `main.py` boots.
- **AC:** `uvicorn app.main:app` runs; `/api/health` → 200; DB file auto-creates
  with both tables.
- **Verify:** curl health; inspect sqlite tables.

### [x] T2 Auth (single password JWT)
`POST /api/auth/login` verifies bcrypt-hashed `APP_PASSWORD_HASH`, issues HS256
JWT. `get_current_user` dependency guards routes.
- **AC:** correct pw → token; wrong pw → 401; protected route without token → 401.
- **Verify:** curl login good+bad; curl protected route with/without token.

### [x] T3 Folder CRUD
`GET/POST/PATCH/DELETE /api/folders`. Delete cascades to maps. List returns
name + map count + updated_at.
- **AC:** create/rename/list/delete all work; delete removes child maps.
- **Verify:** curl sequence; confirm cascade in DB.

### [x] T4 Map CRUD
`GET .../maps`, `POST .../maps`, `GET/PUT/DELETE /api/maps/{id}`. List omits
`data`; detail returns full JSON. PUT bumps `updated_at`.
- **AC:** create map with JSON data, fetch full, update, list (no data), delete.
- **Verify:** curl round-trip; check `updated_at` bump.

### [x] T6 Format conversion + endpoints
`format/opml.py` (JSON↔OPML), `format/markdown.py` (indent→JSON tree). Wire
`POST /api/maps/{id}/export/opml` and `POST .../maps/import`.
- **AC:** JSON→OPML→JSON preserves tree; markdown `- a\n  - b` → 2-level tree.
- **Verify:** pytest round-trip tests; curl import returns new map.

**◆ Checkpoint A — ✅ PASSED: 12 pytest green (auth, folder/map CRUD, cascade, OPML round-trip, markdown import).**

## Phase 2 — Frontend

### [x] T5 Frontend skeleton
Vite + React 18 + TS + Tailwind + shadcn/ui + React Router. Routes:
`/login`, `/` (folders), `/folder/:id`, `/map/:id`.
- **AC:** `npm run dev` serves; routes render placeholders; Tailwind+shadcn work.

### [x] T7 dataService + apiClient + login
`apiClient.ts` (apiFetch + JWT from localStorage), `dataService.ts` (all calls),
Zustand auth store, Login page, route guard.
- **AC:** login against local backend stores token; guarded routes redirect when
  logged out.
- **Verify:** browser login flow against running backend.

### [x] T8 FolderList + FolderView
FolderList: list/create/rename/delete folders. FolderView: list/create/delete
maps in a folder; click → `/map/:id`.
- **AC:** full folder + map management works against real API.
- **Verify:** browser CRUD round-trip.

### [x] T9 MapEditor (mind-elixir)
Install `mind-elixir` + `mind-elixir-react`. Mount editor with map `data`; drag
nodes between levels; Save → PUT `getData()`; full-screen present; PNG/SVG export.
- **AC:** open map, edit, drag node across level, save, reload → persisted.
- **Verify:** browser; reload confirms persistence. (Verify wrapper API on install.)

### [x] T10 Import/export UI
Buttons: import OPML/markdown into folder (→ new map), export current map to
OPML, export PNG/SVG (mind-elixir built-in).
- **AC:** import a markdown list → new map renders; export OPML downloads.

**◆ Checkpoint B — 待用户浏览器验证: folder→map→拖节点→存→刷新仍在。** (代码就绪;API 链路+构建已自动验证,视觉拖拽需人工)

## Phase 3 — Deploy

### [x] T11 Deploy
`deploy.sh` (build frontend → rsync dist; rsync backend → systemd restart).
Nginx site (static + `/api` proxy), systemd unit, SQLite path + gitignore.
- **AC:** `./deploy.sh` deploys; server URL serves app; login + round-trip work
  cross-device.

**◆ Checkpoint C — 待部署: deploy.sh + docs/deploy/ 就绪;服务器需一次性配置(见 docs/deploy/README.md)。**
