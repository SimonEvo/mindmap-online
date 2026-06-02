# Server setup (one-time)

Mirrors the epq-tutor-dashboard pattern: Nginx static + `/api` proxy, backend
under systemd. Aliyun ECS.

## 1. Layout on server
```
/opt/mindmap/dist/          # built frontend (rsync'd by deploy.sh)
/opt/mindmap-backend/       # FastAPI code + .venv + mindmap.db + .env
```

## 2. Backend .env (create on server, never commit)
```
DATABASE_URL=sqlite:////opt/mindmap-backend/mindmap.db
APP_PASSWORD_HASH=<bcrypt hash>
JWT_SECRET=<long random string>
```
Generate the hash:
```
cd /opt/mindmap-backend
.venv/bin/python -c "from app.auth import hash_password; print(hash_password('YOUR_PASSWORD'))"
```
Note the 4 slashes in DATABASE_URL = absolute path.

## 3. systemd unit → /etc/systemd/system/mindmap.service
See `mindmap.service.example`. Then:
```
systemctl daemon-reload
systemctl enable --now mindmap
```

## 4. Nginx site → /etc/nginx/sites-enabled/mindmap
See `nginx.conf.example`. Then:
```
nginx -t && systemctl reload nginx
```

## 5. Deploy from laptop
```
./deploy.sh            # uses default server IP
./deploy.sh 1.2.3.4    # or pass one
```

The SQLite DB lives only on the server and is never overwritten by deploy
(`*.db` excluded from rsync). Back it up by copying the single file.
