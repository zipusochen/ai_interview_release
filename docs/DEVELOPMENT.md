# 开发环境

## 一键准备

```bash
cd ai_interview
bash scripts/setup_dev.sh
```

脚本会完成：

- 创建 `.venv`
- 安装 `requirements.txt`
- 创建 `.env`
- 执行数据库迁移
- 从 `generated_question_bank/` 重建 `chroma_db/`
- 安装前端依赖

## 手动启动

后端：

```bash
source .venv/bin/activate
python manage.py runserver 127.0.0.1:8000
```

前端：

```bash
cd frontend
npm run dev -- --host 0.0.0.0
```

## 常用检查

```bash
python scripts/check_environment.py
python scripts/verify_chroma_import.py
python manage.py check
python manage.py test
cd frontend && npm run build
```

## 开发注意事项

- `.env` 只放本机密钥，不要进入 release 包。
- 当前 LLM 统一走 Xiaomi MiMo：`MIMO_API_KEY` 必填，`MIMO_MODEL` 默认 `mimo-v2.5-pro`。
- 面试开始时会使用 ChromaDB `knowledge_chunks` 做 RAG 召回，并将结果固化为 5 题题单；面试过程中按题单顺序推进。
- 修改题库 JSONL 后，运行 `python scripts/ingest_question_bank.py --rebuild`。
- 若后端已经启动，重建 ChromaDB 后建议重启 Django 进程。
- `tools/legacy/` 是早期实验代码，正式功能不要依赖它。
