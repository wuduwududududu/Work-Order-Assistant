# AI 工单运营助手

## 项目简介

这是一个面向售后、IT 支持和运营问题处理场景的流程型 AI 应用。用户提交工单后，系统自动完成分类、关键信息提取、处理建议生成、结果存储和日报汇总。

这个项目的定位是展示 `AI + 业务流程自动化`，与知识库问答类项目形成明确分工。

## 核心能力

- 工单录入页
- AI 自动分类
- 关键信息提取
- 处理建议生成
- SQLite 结果存储
- 列表页查看与筛选
- 日报摘要生成
- 预留 CSV / 飞书表格集成扩展点

## 技术栈

- FastAPI
- Jinja2
- SQLite
- SQLAlchemy
- DeepSeek API
- Pydantic
- pytest

## 环境变量

复制 `.env.example` 为 `.env`，并填写：

- `DEEPSEEK_API_KEY`
- `DEEPSEEK_BASE_URL`
- `DEEPSEEK_MODEL`
- `DATABASE_URL`

默认模型名为 `deepseek-chat`。

## 启动方式

1. 安装依赖：`pip install -r requirements.txt`
2. 配置环境变量：复制 `.env.example` 为 `.env`
3. 启动服务：`uvicorn app.main:app --reload --port 8001`
4. 浏览器访问：`http://127.0.0.1:8001`

## 演示流程

1. 在录入页提交 3 条不同类型的工单
2. 查看工单详情页中的结构化结果
3. 打开工单列表页按分类和升级状态筛选
4. 打开日报页讲解运营摘要

## 面试讲解重点

- 这不是知识库问答，而是流程型 AI 应用
- 模型输出被结构化约束，并在服务端做二次标准化
- 结果会回写数据库，而不是只停留在聊天窗口
- 日报页体现了从单条工单处理到整体运营辅助的能力扩展
