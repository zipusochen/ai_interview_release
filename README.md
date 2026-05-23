# 智面通 AI 模拟面试平台

智面通是一个全栈 AI 模拟面试系统，包含岗位化题库、RAG 题单召回、文字/语音作答、TTS 面试官播报、沉浸模式、成长画像和可选数字人视频面试官。

本仓库按两个版本视角整理：

- 开发版本：保留源码、原始题库、检查脚本和开发文档，方便继续迭代。
- Release 版本：面向交付部署，排除密钥、虚拟环境、运行数据和实验代码。

详细结构见 [docs/PROJECT\_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)。

## 目录结构

```text
.
├── config/                    # Django 配置
├── interview_api/             # API、认证、用户资料、会话和成长数据
├── interview_core.py          # 面试引擎、RAG 检索、LLM 调用和评分逻辑
├── voice_input/               # 语音识别、TTS、SadTalker 服务封装
├── frontend/                  # Vue 3 + Vite 前端
├── generated_question_bank/   # 原始题库 JSONL
├── chroma_db/                 # 已导入的 ChromaDB 题库
├── scripts/                   # 安装、检查、导入和打包脚本
├── docs/                      # 开发与 release 文档
├── tools/legacy/              # 早期实验代码，不属于正式运行链路
├── assets/                    # 面试官头像等静态素材
├── requirements.txt           # Python 依赖
└── manage.py                  # Django 管理入口
```

## 环境要求

- Python 3.10+，推荐 Python 3.12
- Node.js 18+
- ffmpeg
- 可访问 Xiaomi MiMo API 的网络环境

Ubuntu/Debian：

```bash
sudo apt update
sudo apt install -y ffmpeg
```

## 快速部署

在项目根目录执行：

```bash
bash scripts/setup_release.sh
```

脚本会安装后端依赖、初始化数据库、检查或导入题库、安装前端依赖并构建前端。

如果只做开发环境准备：

```bash
bash scripts/setup_dev.sh
```

更多说明见：

- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/RELEASE.md](docs/RELEASE.md)

## 环境变量

复制模板并填写自己的密钥：

```bash
cp .env.example .env
```

必填：

```text
MIMO_API_KEY=你的 Xiaomi MiMo Key
```

常用可选项：

```text
MIMO_MODEL=mimo-v2.5-pro
MIMO_BASE_URL=https://token-plan-sgp.xiaomimimo.com/v1
TTS_PROVIDER=edge
WHISPER_MODEL_SIZE=base
WHISPER_LANGUAGE=zh
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
```

`.env` 不进入 release 包，不要提交或发给他人。

## 题库

Release 包应包含已导入好的 `chroma_db/`。如需从 JSONL 重新构建：

```bash
source .venv/bin/activate
python scripts/ingest_question_bank.py --rebuild
python scripts/verify_chroma_import.py
```

当 `verify_chroma_import.py` 返回 `ready: true`，并且 `knowledge_chunks`、`question_bank` 均大于 0，题库可用。

如果后端已启动，重建 ChromaDB 后建议重启 Django 进程。

## 启动服务

后端：

```bash
source .venv/bin/activate
python manage.py runserver 
```

局域网访问：

```bash
python manage.py runserver 0.0.0.0:8000
```

前端开发服务：

```bash
cd frontend
npm run dev -- --host 0.0.0.0
```

默认访问：

```text
http://127.0.0.1:5173/
```

Vite 代理：

```text
/api   -> http://127.0.0.1:8000
/media -> http://127.0.0.1:8000
```

## 常用检查

```bash
source .venv/bin/activate
python scripts/check_environment.py
python scripts/verify_chroma_import.py
python manage.py check
python manage.py test
cd frontend && npm run build
```

## 生成 Release 交付目录

```bash
python scripts/build_release_package.py
```

默认输出：

```text
build/ai_interview_release/
```

该目录会排除 `.env`、`.venv/`、`frontend/node_modules/`、`db.sqlite3`、`media/`、缓存和 `tools/legacy/`。

## 功能说明

- 用户注册、登录、资料和头像
- 岗位选择与模拟面试会话
- RAG 题单召回：面试开始时从 ChromaDB 知识片段库召回候选主题，固化为 5 题题单
- 文字回答和语音回答
- 面试官 TTS 播报
- 沉浸模式语音对话
- 单题反馈、整场总结、成长趋势和推荐资源
- 可选 SadTalker 数字人视频面试官

## 常见问题

### `/api/session/start/` 返回 503

优先检查题库和密钥：

```bash
python scripts/verify_chroma_import.py
python scripts/check_environment.py
```

如果题库为空：

```bash
python scripts/ingest_question_bank.py --rebuild
```

如果 `MIMO_API_KEY` 为空，请填写 `.env` 后重启后端。Token Plan 用户需要使用对应的 `token-plan-...xiaomimimo.com/v1` 地址。

### 前端打不开后端接口

确认后端在 `8000`，前端在 `5173`。局域网访问时，后端需要使用：

```bash
python manage.py runserver 0.0.0.0:8000
```

