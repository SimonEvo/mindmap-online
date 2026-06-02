# Implementation Plan — mindmap-online

Based on `SPEC.md`. Vertical slices, dependency-ordered. Each task ends in
something runnable/verifiable. Checkpoints (◆) gate phase transitions.

## Dependency graph

```
T1 backend skeleton ──┬─ T2 auth ──┬─ T3 folder CRUD ── T4 map CRUD ──┬─ T6 format convert
                      │            │                                  │
                      └────────────┴── (◆ API verified via curl) ─────┘
                                                                       │
T5 frontend skeleton ── T7 dataService+auth+login ── T8 FolderList/View ┘
                                                          │
                                                  T9 MapEditor (mind-elixir)
                                                          │
                                                  T10 import/export UI
                                                          │
                                                  ◆ full local round-trip
                                                          │
                                                  T11 deploy (Nginx+systemd+deploy.sh)
```

Backend (T1–T4,T6) and frontend skeleton (T5) can proceed in parallel; frontend
data layer (T7+) depends on backend API being curl-verified.

## Slicing principle

Each task is one complete vertical path (model→schema→router→curl test), not a
horizontal layer. Frontend tasks each render + round-trip through real API.

## Checkpoints

- **◆ A — API verified:** after T4+T6, all endpoints pass curl/pytest. Gate
  before wiring frontend data layer.
- **◆ B — local round-trip:** after T10, create folder → map → drag node →
  save → reload → persisted, in browser against local backend. Gate before
  deploy.
- **◆ C — deployed:** after T11, same round-trip on server URL, cross-device.

## Risks / watch

- mind-elixir React wrapper version + `getData/init` shape — verify actual API
  on install (T9), don't assume.
- OPML round-trip loses positions/colors by design — test asserts tree only.
- SQLite file path + gitignore + systemd working dir must agree (T11).
