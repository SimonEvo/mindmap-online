# CLAUDE.md

Always respond in Chinese (Simplified).

## 项目概述
自托管交互式思维导图工具,单人自用(EPQ 家教上课展示)。**任意深度文件夹树**
(folders.parent_id 自引用)→ 文件夹内含子文件夹 + 多张图。文件夹可换父、图可
跨文件夹移动(防环:不能移到自己的子孙下)。拖节点改层级(mind-elixir),数据存
服务器。替代 xmind(免费版云存储有限)。

意图见 `docs/intent/mindmap-tool.md`,规格见 `SPEC.md`,任务见 `tasks/`。

## 仓库结构
```
mindmap-online/
├── frontend/   # React 19 + Vite 8 + TS + Tailwind 4 + zustand + react-router 7 + mind-elixir 5
├── backend/    # FastAPI + SQLAlchemy + SQLite + python-jose(JWT) + bcrypt
├── deploy.sh   # 构建前端 + rsync 前后端 + 重启 systemd
└── docs/deploy/  # nginx / systemd / 服务器 setup
```

## 常用命令
```bash
# 后端开发(8002)
cd backend && APP_PASSWORD_HASH=$(.venv/bin/python -c "from app.auth import hash_password; print(hash_password('PW'))") \
  JWT_SECRET=dev .venv/bin/uvicorn app.main:app --reload --port 8002

# 后端测试
cd backend && .venv/bin/python -m pytest -q

# 前端开发(5173,自动代理 /api → 8002)
cd frontend && npm run dev

# 部署
./deploy.sh [server_ip]
```

## 架构要点
- 前端所有 API 调用经 `frontend/src/lib/dataService.ts`;`apiClient.ts` 附 JWT、
  401 自动登出。
- mind-elixir **样式必须手动引**:`import 'mind-elixir/style.css'`(JS 不自动注入,
  漏了节点全无样式堆成一坨)。已在 `MapEditor.tsx` 引入。
- mind-elixir 用 **core 直接集成**(非 React wrapper,避版本风险),见
  `pages/MapEditor.tsx`:`new MindElixir({el,direction,draggable})` → `init(data)`,
  保存 = `getData()` JSON 字符串 → `PUT /api/maps/{id}`。
- 后端把 map 的 `data`(mind-elixir JSON)当**不透明字符串**存取,只在
  `format/` 里解析(OPML/markdown 转换)。
- list 端点省 `data`(轻量),detail 端点返回全量。

## 硬性约束
- JWT / 密码 hash 不得 log 或出现在错误信息中。
- 后端不解析/改动 `data` JSON(除 `format/` 转换器)。
- 不加多用户 / 协作 / 第 3 层 sheet / .xmind 原生互通。
- SQLite 需 `PRAGMA foreign_keys=ON`(已在 `database.py` 挂 connect 事件)cascade 才生效。

## 数据库表
`folders`(含 `parent_id` 自引用,ON DELETE CASCADE → 删文件夹连子文件夹+图一起删)
/ `mindmaps`(`folder_id` FK)。详见 `backend/app/models.py`。
- 名称唯一性:**同级**唯一(不同父下可重名)。
- 无 Alembic;`main.py::_migrate()` 做幂等 ALTER(缺列才加),不动现有数据。

## 当前状态
后端 ◆A 全绿(12 pytest)。前端构建通过 + 端到端 API 链路(vite 代理)验证。
待办:浏览器视觉验证(拖节点/存/刷新 = ◆B)、服务器部署(◆C,需 `docs/deploy/README.md` 一次性配置)。
