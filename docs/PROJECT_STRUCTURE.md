# 项目结构说明

本项目按“开发版本”和“交付版本”两个视角组织。

## 根目录

```text
.
├── README.md                  # 快速部署入口，面向交付使用者
├── manage.py                  # Django 管理入口
├── main.py                    # 命令行面试调试入口
├── interview_core.py          # 面试引擎、RAG 题单召回、LLM 调用、评分与报告
├── requirements.txt           # 后端依赖
├── .env.example               # 环境变量模板，交付时保留
├── config/                    # Django 配置
├── interview_api/             # API、认证、用户资料、面试会话、成长数据
├── voice_input/               # 语音转写、TTS、SadTalker 服务封装
├── frontend/                  # Vue 3 + Vite 前端
├── generated_question_bank/   # 可重新导入的 JSONL 原始题库
├── chroma_db/                 # 已导入的 ChromaDB 题库，release 包应包含
├── scripts/                   # 安装、检查、导入、打包脚本
├── docs/                      # 开发和发布说明
├── assets/                    # 面试官头像等素材
└── tools/legacy/              # 早期实验脚本，不进入正式运行链路
```

## 开发版本

开发版本保留源码、原始 JSONL 题库、脚本、文档和可选实验工具。开发者可以重新导入题库、调整前端、运行测试和构建 release 包。

开发版本常见本地生成物：

- `.venv/`
- `.env`
- `db.sqlite3`
- `frontend/node_modules/`
- `frontend/dist/`
- `media/`
- `interview_logs.jsonl`
- `interview_sessions.jsonl`
- `__pycache__/`

这些都不应该作为源码提交或手工交付。

## Release 版本

Release 版本面向“拿到即可部署”。它应该包含：

- 后端源码：`manage.py`、`config/`、`interview_api/`、`interview_core.py`、`voice_input/`
- 前端源码和锁文件：`frontend/src/`、`frontend/public/`、`frontend/package*.json`
- 题库：`generated_question_bank/` 和已导入的 `chroma_db/`
- 安装与检查脚本：`scripts/`
- 文档：`README.md`、`docs/`
- 环境模板：`.env.example`
- 素材：`assets/`、`icon.png`、`logo.jpg`

Release 版本不应该包含：

- `.env` 或任何密钥
- `.venv/`
- `frontend/node_modules/`
- `db.sqlite3`
- 用户上传媒体 `media/`
- 运行日志、面试记录和 Python 缓存
- `tools/legacy/` 可按需排除；默认打包脚本不会把它放入 release 包

生成 release 目录：

```bash
python3 scripts/build_release_package.py
```

默认输出：

```text
build/ai_interview_release/
```
