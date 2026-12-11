# SciFit 科学健身小程序（uni-app Vue 3 + FastAPI + PostgreSQL/pgvector + RAG Agent）

一款兼顾**健身房力量举/增肌**与**居家减脂塑形**的循证科学健身小程序，内置 **RAG + Agent 智能科学健身教练**。

## 文档导航
- 产品需求文档：[docs/PRD.md](docs/PRD.md)
- 系统架构与部署方案：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- GitHub 开源框架与生态选型：[docs/OSS_FRAMEWORKS.md](docs/OSS_FRAMEWORKS.md)

## 核心特性
- **科学评估引擎**：Mifflin-St Jeor 公式自动测算 BMR/TDEE 与三大营养素（蛋白质/碳水/脂肪），自动匹配健身房或居家分化方案。
- **沉浸式训练记录器**：每组直接对比上次历史成绩（渐进超负荷）、支持 RPE、自动 Epley 1RM 估算与 PR 突破提示、组间休息倒计时与本地离线备份。
- **科学数据看板**：按主/辅肌群折算周有效组数（对照 MEV/MAV/MRV 区间）、体重原始值 + 7 日移动平均线（MA7）。
- **RAG + Agent 智能科学教练**：
  - 检索内置循证运动科学知识库（返回引用来源与相关度）；
  - 支持 5 项 Agent 工具调用（读取档案、复盘周容量、按伤病禁忌检索替代动作、重算营养、生成结构化计划草案并**一键导入小程序**）；
  - 支持任意 OpenAI 兼容大模型（DeepSeek / 通义千问 / OpenAI / Gemini），未配置 Key 时自动降级为内置离线 RAG+规则引擎，开箱即用。

## 快速启动

### 1. 启动后端（FastAPI）
```bash
cd apps/api
cp .env.example .env   # 可选：填入 LLM_API_KEY（不填也能跑内置本地 RAG Agent）
uv venv .venv
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
访问 Swagger 接口文档：`http://127.0.0.1:8000/docs`

> 如需批量导入 GitHub 开源 `yuhonas/free-exercise-db` 动作库：
> ```bash
> .\.venv\Scripts\python.exe scripts/import_free_exercise_db.py
> ```

### 2. 启动前端（uni-app Vue 3）
```bash
cd apps/miniapp
npm install
npm run dev:h5          # H5 浏览器快速联调预览
npm run build:mp-weixin # 编译微信小程序产物（导入微信开发者工具）
```

### 3. 生产一键部署（PostgreSQL + pgvector + FastAPI）
```bash
docker compose up -d --build
```
