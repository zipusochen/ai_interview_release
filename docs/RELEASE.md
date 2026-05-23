# Release 交付与部署

## 生成交付目录

在开发目录中执行：

```bash
python3 scripts/build_release_package.py
```

默认生成：

```text
build/ai_interview_release/
```

这个目录会排除 `.env`、`.venv`、`node_modules`、`db.sqlite3`、`media`、缓存和旧实验代码。

## Release 目录部署

进入交付目录：

```bash
cd build/ai_interview_release
```

安装：

```bash
bash scripts/setup_release.sh
```

填写 `.env`：

```text
MIMO_API_KEY=你的 Xiaomi MiMo Key
MIMO_MODEL=mimo-v2.5-pro
MIMO_BASE_URL=https://token-plan-sgp.xiaomimimo.com/v1
TTS_PROVIDER=edge
WHISPER_MODEL_SIZE=base
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
```

检查：

```bash
source .venv/bin/activate
python scripts/check_environment.py
python scripts/verify_chroma_import.py
python manage.py check
```

启动：

```bash
python manage.py runserver 0.0.0.0:8000
```

前端开发服务：

```bash
cd frontend
npm run dev -- --host 0.0.0.0
```

生产构建：

```bash
cd frontend
npm run build
```

## 交付前核对

- `.env` 不在交付包内。
- `chroma_db/` 已存在且 `python scripts/verify_chroma_import.py` 返回 `ready: true`。
- `python manage.py test` 通过。
- `frontend/package-lock.json` 存在，release 安装使用 `npm ci`。
- README 中的启动命令和实际目录一致。
