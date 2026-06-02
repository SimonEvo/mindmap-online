# Mindmap Tool — Confirmed Intent

> Output of `interview-me`, 2026-06-02. Confirmed by user ("都对").

## Outcome
Self-hosted interactive mindmap tool. Build maps live + drag nodes freely
across levels (xmind-like). Data stored on own server → no storage cap.

## User
Just the tutor (single user). Used live during class — jotting nodes while
discussing problems with a student, and presenting.

## Why now
xmind free tier has a cloud-storage limit; user has hit it.

## Organization
Folder per student → multiple mindmaps inside. 2 levels. No 3rd "sheet" layer.

## Storage
Server backend + DB. Cross-device (prep on laptop, teach on desktop).

## Format
- Native: **JSON** (hierarchy + node positions + collapse state + colors)
- Interop: **OPML** import/export (move to/from xmind)
- Entry: **Markdown** indented list as a lightweight import seed

## Relationship to other projects
Fully independent app. Own deploy, own login (single user). Does NOT touch the
epq-tutor-dashboard's old (unused) mindmap feature. No coupling to dashboard
student table.

## Success criteria
Can replace xmind for daily use: live node-dragging feels smooth, unlimited
map storage, open a map on another device and keep going.

## Out of scope
1. No linkage to dashboard student roster
2. No xmind-style single-file-multi-sheet 3rd level
3. No multi-user / collaboration
4. No native `.xmind` format interop

## Stack (proposed, reuse dashboard conventions)
- Frontend: React 18 + Vite + TS + Tailwind + shadcn/ui
- Backend: FastAPI + DB (MySQL like dashboard, or SQLite — TBD, single user)
- Deploy: Nginx + systemd on Aliyun ECS, `deploy.sh` pattern
- Render lib: **mind-elixir** (MIT). Drag-between-levels default, JSON native
  (`getData`/`init`), built-in PNG/SVG export, node colors, collapse, React
  wrapper `mind-elixir-react`. Gaps to fill ourselves: OPML (~50-line JSON↔OPML
  XML adapter) and markdown import (indented-list → JSON tree, or custom parser).
