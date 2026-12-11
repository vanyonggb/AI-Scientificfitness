# 科学健身小程序 — 系统架构与部署方案

> **前端技术栈**：uni-app (Vue 3 + TypeScript + Vite + Pinia)  
> **后端技术栈**：FastAPI (Python) + SQLAlchemy 2.0 (Async) + PostgreSQL 16 + `pgvector`  
> **AI & RAG 引擎**：兼容 OpenAI 协议的 LLM 客户端 + 混合检索（`pgvector` 语义检索 + 关键词打分兜底）+ 原生 Function Calling Agent  

---

## 1. 整体系统架构

```mermaid
flowchart LR
    subgraph Client["前端：uni-app (Vue 3) 微信小程序 / H5"]
        UI["页面与组件<br/>首页 / 计划 / 训练记录器 / 数据看板 / AI教练"]
        Store["Pinia 状态管理<br/>Local-First 本地离线缓存"]
        Sci["前端实时科学引擎<br/>1RM / BMR / TDEE / 组间计时"]
    end

    subgraph Backend["后端：FastAPI (Python)"]
        API["REST API 路由层<br/>/auth /profile /exercises /plans /sessions /analytics /coach"]
        CoachAgent["RAG + Agent 科学教练引擎<br/>Tool Calling 循环 + 上下文拼装"]
        RAG["知识检索模块<br/>文档切块 / Embedding / 混合检索"]
        Tools["Agent 工具集<br/>档案查询 / 容量复盘 / 动作替换 / 营养计算 / 计划生成"]
    end

    subgraph Data["数据与基础设施 (Docker Compose)"]
        PG[("PostgreSQL 16 + pgvector<br/>业务关系表 + 知识向量表")]
        KB["Markdown 循证知识库<br/>docs/knowledge_base/"]
        OSS["free-exercise-db<br/>开源动作库种子"]
    end

    LLM["外部大模型 API<br/>(OpenAI / DeepSeek / 通义千问 / Gemini 兼容接口)"]

    Client -->|HTTPS / JSON| API
    API --> PG
    API --> CoachAgent
    CoachAgent --> RAG
    CoachAgent --> Tools
    Tools --> PG
    RAG --> PG
    KB -->|入库脚本| RAG
    OSS -->|导入脚本| PG
    CoachAgent -->|Chat + Tool Calling| LLM
    RAG -->|Embedding API / 本地兜底| LLM
```

---

## 2. 为什么选择 FastAPI + PostgreSQL (`pgvector`)？

1. **AI / RAG 原生生态优势**：相比 NestJS，Python + FastAPI 对 RAG 文档切块、Embedding、向量检索和 Agent Tool Calling 的生态支持最成熟，开发迭代快。
2. **单库双用（PostgreSQL + `pgvector`）**：业务关系数据（用户、动作、训练日志）与 RAG 向量数据统一存储在 PostgreSQL 中，无需额外维护 Milvus/Chroma 等独立向量数据库，**大幅降低个人/小团队的服务器内存占用与运维成本**。
3. **离线降级与零依赖开发体验**：
   - 本地开发默认支持 **SQLite / PostgreSQL 自动切换**（无 Docker 时也能一键启动后端联调；生产环境通过 Docker Compose 一键拉起 `pgvector/pgvector:pg16`）。
   - RAG 检索支持**双模式**：配置了 Embedding API Key 时走高精度语义向量检索（`pgvector` 余弦相似度）；未配置 Key 时自动降级为内置中文分词 TF-IDF / BM25 关键词检索 + 规则化科学教练回复，确保系统在无外网 Key 情况下也能完整演示和测试。

---

## 3. Monorepo 工程目录结构

```text
Scientific Fitness Mini-Program/
├── docs/                          # 产品、架构与开源选型文档
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   └── OSS_FRAMEWORKS.md
├── docker-compose.yml             # 一键部署 PostgreSQL(pgvector) + FastAPI 后端
├── apps/
│   ├── api/                       # FastAPI 后端工程
│   │   ├── app/
│   │   │   ├── main.py            # 应用入口、CORS、生命周期与种子初始化
│   │   │   ├── core/              # 配置、数据库会话、安全与科学计算公式
│   │   │   ├── models/            # SQLAlchemy ORM 数据模型（含知识库向量表）
│   │   │   ├── schemas/           # Pydantic 请求/响应模型
│   │   │   ├── api/v1/            # REST 接口路由
│   │   │   ├── services/          # 业务逻辑（训练分析、RAG 检索、Agent 教练）
│   │   │   └── data/              # 开源动作库种子 & 循证健身知识库 Markdown
│   │   ├── tests/                 # pytest 自动化接口与科学算法测试
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   └── miniapp/                   # uni-app (Vue 3 + Vite + TS) 小程序前端
│       ├── src/
│       │   ├── pages/             # 核心页面（首页、计划、训练记录器、数据、AI教练、我的）
│       │   ├── stores/            # Pinia 状态（用户档案、进行中训练、离线同步）
│       │   ├── api/               # 请求封装与模块 API
│       │   ├── utils/             # 科学计算引擎（1RM/TDEE/均线）
│       │   └── styles/            # 深色/运动主题变量与通用样式
│       ├── index.html
│       ├── package.json
│       └── vite.config.ts
└── README.md                      # 项目总览与本地启动/部署指南
```

---

## 4. 部署方案

### 4.1 生产环境一键部署（Docker Compose）
使用 `pgvector/pgvector:pg16` 官方镜像与 `apps/api/Dockerfile`，在任意 Linux 云服务器（2C2G 起即可流畅运行）执行：
```bash
cp apps/api/.env.example apps/api/.env
# 填入 LLM_API_KEY / LLM_BASE_URL（支持 DeepSeek、Qwen、OpenAI、Gemini 等任意 OpenAI 兼容接口）
docker compose up -d --build
```
前端小程序使用 `npm run build:mp-weixin` 编译生成 `dist/build/mp-weixin`，导入**微信开发者工具**即可真机预览与提审发布。
