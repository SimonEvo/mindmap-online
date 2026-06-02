# SPEC — mindmap-online

Self-hosted interactive mindmap tool. Single user (the tutor). Build maps live
while teaching, drag nodes freely across levels (xmind-like), store on own
server with no cap. Replaces xmind for daily use.

Source intent: `docs/intent/mindmap-tool.md`.

---

## 1. Objective

- **What:** Web app to create/edit interactive mindmaps, organized as folders
  (one per student) each holding multiple maps. Data persisted server-side.
- **User:** Single tutor. Used live in class (jot + drag nodes) and to present.
- **Why:** xmind free tier hit its cloud-storage cap.
- **Success:** Live node-dragging feels smooth; unlimited maps stored; open a
  map on another device and keep going; can present full-screen to a student.
- **Non-goals:** no dashboard student-roster coupling; no 3rd "sheet" level; no
  multi-user/collaboration. (`.xmind` *import* added post-spec — one map per
  sheet, structure only; `.xmind` *export* still out of scope.)

---

## 2. Tech Stack

- **Frontend:** React 18 + Vite + TypeScript + Tailwind + shadcn/ui + Zustand +
  React Router v6 (mirror epq-tutor-dashboard conventions).
- **Mindmap render:** `mind-elixir` (MIT) via `mind-elixir-react`. Drag-between-
  levels default; JSON `getData()`/`init()`; built-in PNG/SVG export; node
  colors; collapse/expand.
- **Backend:** FastAPI + SQLAlchemy + **SQLite** + python-jose (JWT) +
  passlib (bcrypt).
- **Deploy:** Nginx + systemd on Aliyun ECS, `deploy.sh` pattern.

---

## 3. Data Model

### Folder (per student)
| field | type | notes |
|---|---|---|
| id | int PK | |
| name | str | student name / label, unique |
| created_at | datetime | |
| updated_at | datetime | |

### Mindmap
| field | type | notes |
|---|---|---|
| id | int PK | |
| folder_id | int FK → folder | cascade delete |
| title | str | |
| data | TEXT (JSON) | mind-elixir `getData()` output — hierarchy + node positions + collapse + colors |
| created_at | datetime | |
| updated_at | datetime | bumped on every save |

2-level only: Folder → Mindmap. No sheet layer.

---

## 4. API

All routes under `/api`. JWT required except `/api/auth/login`.

| method | path | body / returns |
|---|---|---|
| POST | `/api/auth/login` | `{password}` → `{token}` |
| GET | `/api/folders` | list folders (id, name, map count, updated_at) |
| POST | `/api/folders` | `{name}` → folder |
| PATCH | `/api/folders/{id}` | `{name}` → folder (rename) |
| DELETE | `/api/folders/{id}` | cascade-deletes its maps |
| GET | `/api/folders/{id}/maps` | list maps in folder (id, title, updated_at; no data) |
| POST | `/api/folders/{id}/maps` | `{title, data?}` → map |
| GET | `/api/maps/{id}` | full map incl. `data` JSON |
| PUT | `/api/maps/{id}` | `{title?, data?}` → map (save) |
| DELETE | `/api/maps/{id}` | |
| POST | `/api/maps/{id}/export/opml` | → OPML XML (download) |
| POST | `/api/folders/{id}/maps/import` | OPML or markdown body → new map |

List endpoints omit `data` (light payload, like dashboard's StudentSummary).
Detail endpoint returns full JSON.

### Format conversion (own code)
- **JSON ↔ OPML:** ~50-line adapter. OPML `<outline text=...>` tree ↔ mind-elixir
  node tree. Positions/colors dropped on OPML export (OPML is structure-only).
- **Markdown → JSON:** indented `-` list → node tree, indent depth = level.
  Import-only seed.

---

## 5. Project Structure

```
mindmap-online/
├── frontend/                 # React + Vite
│   ├── src/
│   │   ├── lib/
│   │   │   ├── dataService.ts    # all API calls funnel here
│   │   │   └── apiClient.ts      # apiFetch + JWT attach
│   │   ├── store/                # Zustand
│   │   ├── components/           # shadcn/ui + app components
│   │   ├── pages/                # FolderList, FolderView, MapEditor
│   │   └── format/               # opml.ts, markdown.ts (client or server-side)
│   └── ...
├── backend/                  # FastAPI
│   ├── app/
│   │   ├── main.py
│   │   ├── models.py             # Folder, Mindmap
│   │   ├── schemas.py
│   │   ├── auth.py               # single-password JWT
│   │   ├── routers/              # folders, maps, auth
│   │   └── format/               # opml.py, markdown.py
│   └── mindmap.db                # SQLite (gitignored)
├── docs/intent/mindmap-tool.md
├── deploy.sh
├── SPEC.md
└── CLAUDE.md
```

---

## 6. Auth

- Single password stored as bcrypt hash in env var (`APP_PASSWORD_HASH`).
- `POST /api/auth/login` verifies → issues JWT (HS256, secret in env), stored in
  frontend localStorage, attached by `apiFetch` as `Authorization: Bearer`.
- No user table. No registration. JWT never logged or returned in errors.

---

## 7. Code Style

- Frontend: match dashboard — functional components, Tailwind utility classes,
  shadcn/ui primitives, all API via `dataService.ts`.
- Backend: FastAPI routers, Pydantic schemas, SQLAlchemy models. Type hints.
- `data` JSON is opaque to backend — stored/returned as-is, never parsed except
  in the format converters.

---

## 8. Testing Strategy

- **Backend (pytest):** auth (good/bad password, missing token), folder CRUD +
  cascade delete, map CRUD, OPML round-trip (JSON→OPML→JSON preserves tree),
  markdown import (indent → levels).
- **Frontend:** smoke test editor mount + save round-trip. Manual verify
  drag-between-levels and full-screen present in browser after deploy.
- Verify gate: `deploy.sh` then hard-refresh, open a map, drag a node, reload,
  confirm persisted.

---

## 9. Boundaries

**Always:**
- Funnel all frontend API calls through `dataService.ts`.
- Treat `data` JSON as opaque in backend except format converters.
- Bump `updated_at` on every map save.

**Ask first:**
- Adding any dependency beyond the stack above.
- Schema changes after first deploy (migration needed).
- Any coupling to epq-tutor-dashboard.

**Never:**
- Log or expose the JWT / password hash.
- Add multi-user, sharing, or collaboration.
- Add a 3rd "sheet" hierarchy level.
- Parse/mutate `data` JSON server-side outside converters.
```
