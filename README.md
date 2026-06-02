# mindmap-online

自托管的交互式思维导图工具。上课现场跟学生讨论时实时记节点、自由拖动改层级,数据
存自己的服务器,无云存储上限。用来替代 xmind 的日常使用。

## 特性

- **交互式思维导图**(基于 [mind-elixir](https://github.com/SSShooter/mind-elixir-core)):拖节点改层级、折叠展开、左键拖动平移、滚轮 / Shift+滚轮平移
- **任意深度文件夹树**:文件夹里套文件夹(按学生 / 课题组织),文件夹可换父、思维导图可跨文件夹移动(防环)
- **导入**:Markdown 缩进列表、OPML、`.xmind`(支持 Zen 与旧版,一个 sheet 转一张图)
- **导出**:PNG / SVG / OPML
- **分级配色**:根节点深色框、一级白色框、二级透明框
- **单用户登录**:单密码 + JWT
- 数据存服务器(SQLite),跨设备打开继续

## 技术栈

| | |
|---|---|
| 前端 | React 19 · Vite · TypeScript · Tailwind CSS · Zustand · React Router · mind-elixir |
| 后端 | FastAPI · SQLAlchemy · SQLite · python-jose(JWT)· bcrypt |
| 部署 | Nginx(静态 + `/api` 反代)· systemd · 阿里云 ECS |

## 本地开发

前置:Python 3.11+、Node 18+。

```bash
# 1. 后端依赖(首次)
cd backend && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && cd ..

# 2. 前端依赖(首次)
cd frontend && npm install && cd ..

# 3. 一键启动前后端(后端 :8002,前端 :5173,自动代理 /api)
./dev.sh 你的密码
```

打开 http://localhost:5173,用上面设的密码登录。

单独运行:

```bash
# 后端
cd backend && APP_PASSWORD_HASH=$(.venv/bin/python -c "from app.auth import hash_password; print(hash_password('PW'))") \
  JWT_SECRET=dev .venv/bin/uvicorn app.main:app --reload --port 8002

# 前端
cd frontend && npm run dev

# 测试(后端)
cd backend && .venv/bin/python -m pytest -q
```

## 目录结构

```
mindmap-online/
├── frontend/        # React + Vite 前端
│   └── src/
│       ├── lib/         # dataService(所有 API)/ apiClient(JWT)
│       ├── pages/       # FolderView(文件夹树)/ MapEditor / Login
│       ├── components/  # UI primitives / MoveModal
│       └── store/       # Zustand(auth)
├── backend/         # FastAPI 后端
│   └── app/
│       ├── models.py    # Folder(自引用树)/ Mindmap
│       ├── routers/     # auth / folders / maps
│       └── format/      # opml / markdown / xmind 转换
├── docs/
│   ├── intent/      # 需求意图
│   └── deploy/      # Nginx / systemd / 服务器配置
├── dev.sh           # 本地一键启动
└── deploy.sh        # 构建前端 + rsync + 重启服务
```

## 部署

服务器一次性配置见 [`docs/deploy/README.md`](docs/deploy/README.md)(建 `.env`、systemd unit、Nginx site),之后:

```bash
./deploy.sh [server_ip]
```

SQLite 数据库只在服务器上,部署不会覆盖(`*.db` 已从 rsync 排除);备份只需复制那一个文件。

## 数据模型

- `folders`:`parent_id` 自引用构成树,`ON DELETE CASCADE`(删文件夹连子文件夹 + 图一起删);名称**同级**唯一。
- `mindmaps`:`folder_id` 外键,`data` 字段存 mind-elixir 的 JSON(后端当不透明字符串,只在 `format/` 里解析转换)。

## License

见 [LICENSE](LICENSE)。
