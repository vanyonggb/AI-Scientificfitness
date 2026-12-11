# GitHub 开源框架与生态选型调研

针对**科学健身小程序**（强调流畅交互、数据图表可视化、深色模式、快速迭代及未来多端扩展），以下整理了 GitHub 上成熟、高星且活跃的开源框架、组件库、图表方案与健身领域开源参考项目。

---

## 一、 小程序核心开发框架（前端架构）

### 方案 A：uni-app (Vue 3) 生态 —— 【最推荐，开发效率最高】
如果你或团队熟悉 Vue，且希望一套代码未来也能发 H5 / App / 支付宝小程序，这是目前国内生态最省心的方案。

| 项目 | GitHub 仓库 | 核心亮点 |
| :--- | :--- | :--- |
| **uni-app** | `dcloudio/uni-app` | 主流跨端框架，支持 Vue 3 + Vite + TypeScript，小程序插件生态最全 |
| **unibest** | `uni-run/unibest` | **强烈推荐的开源脚手架**。内置 Vue 3 + Vite + TS + UnoCSS + Pinia + 自动路由 + 请求拦截，开箱即用，省去大量基础配置 |
| **wot-design-uni** | `Moonofweisheng/wot-design-uni` | 专为 uni-app Vue 3 打造的现代化 UI 组件库（80+ 组件），**原生支持深色模式**、TS 类型完善、颜值高 |
| **uview-plus** | `ijry/uview-plus` | 社区沉淀极深的 uni-app Vue 3 组件库，业务组件非常丰富 |

### 方案 B：Taro 4 (React / Vue 3) 生态 —— 【React 团队 / 工程化首选】
如果你更偏好 React 生态，或希望采用大厂标准的高度工程化前端架构，首选京东开源的 Taro。

| 项目 | GitHub 仓库 | 核心亮点 |
| :--- | :--- | :--- |
| **Taro** | `NervJS/taro` | 开放式跨端框架（Taro 4 已全面成熟），完美支持 React / Vue 3，支持微信小程序、H5、React Native 及鸿蒙 |
| **Taroify** | `mallfoundry/taroify` | 有赞 Vant 风格的 Taro React 组件库，UI 精致、API 简洁 |
| **NutUI-React** | `jdf2e/nutui-react` | 京东官方推出的 React 多端组件库，深度适配 Taro |

### 方案 C：微信小程序原生开发 —— 【极致轻量、零编译黑盒】
如果确定**只做微信小程序**，且追求最小包体积和原生渲染性能（Skyline 引擎），可以直接用原生 + 官方组件库：

| 项目 | GitHub 仓库 | 核心亮点 |
| :--- | :--- | :--- |
| **TDesign Miniprogram** | `Tencent/tdesign-miniprogram` | **腾讯官方出品**的企业级微信小程序组件库，设计规范现代、原生支持深色模式与 Skyline 渲染 |
| **Vant Weapp** | `youzan/vant-weapp` | 极其经典稳定的轻量级原生小程序组件库，文档清晰、踩坑少 |

---

## 二、 数据可视化图表库（科学健身刚需）

科学健身小程序离不开 **1RM 增长曲线、体重 7 日均线、周训练容量柱状图、肌群分布雷达图**：

1. **uCharts** (`qiun/uCharts`)
   - 专门面向小程序和跨端（uni-app / 微信原生 / Taro）的高性能 Canvas 图表库，包体积小、支持触控交互与平滑曲线，**非常适合小程序场景**。
2. **echarts-for-weixin** (`ecomfe/echarts-for-weixin`)
   - Apache ECharts 官方微信小程序封装，图表种类最全、定制能力极强（注意打包时需通过 ECharts 官网按需定制精简版，避免超出小程序分包体积限制）。

---

## 三、 健身领域开源项目与免费数据集（直接借鉴/复用）

这部分能帮你极大缩短研发周期，避免从零手写几百个健身动作数据和科学算法：

| 项目 | GitHub 仓库 | 价值与用途 |
| :--- | :--- | :--- |
| **free-exercise-db** | `yuhonas/free-exercise-db` | **宝藏数据集！** 公共领域开源的 **800+ 健身动作 JSON 数据库**，包含主/辅目标肌群、所需器械、难度、步骤说明和示范配图。可直接翻译汉化后导入作为小程序动作库冷启动数据。 |
| **wger** | `wger-project/wger` | GitHub 高星开源健身、营养与体重管理系统（Python/Django + REST API）。非常适合参考它的**数据库表结构设计、肌群权重映射和营养素计算模型**。 |
| **GymMane** | `InlitX/GymMane` | 开源力量训练追踪器（React + Node.js），适合参考其**训练计划编排、历史记录对比与渐进超负荷追踪**交互逻辑。 |

---

## 四、 后端与云服务架构选型建议

| 方案 | 代表技术 | 适用阶段与优缺点 |
| :--- | :--- | :--- |
| **微信云开发 (CloudBase)** | 云函数 + 云数据库 + 云存储 | **个人/极速 MVP 首选**。免服务器运维、免域名备案、天然打通微信登录 OpenID；缺点是后期迁移成本略高。 |
| **轻量自建后端** | **NestJS (TS)** 或 **FastAPI (Python)** + PostgreSQL + Prisma | **中长期商业化首选**。前后端统一 TS（若用 NestJS）开发丝滑，关系型数据库（PostgreSQL）极其适合做复杂的训练容量聚合与周期统计查询。 |

---

## 五、 综合推荐组合

- **最省心全栈现代组合（推荐）**：
  - 前端：`unibest`（uni-app + Vue 3 + Vite + TS + UnoCSS）+ `wot-design-uni` + `uCharts`
  - 动作库冷启动：`yuhonas/free-exercise-db`（汉化清洗后入库）
  - 后端：MVP 阶段用微信云开发（或 FastAPI / NestJS + PostgreSQL）
- **如果你偏爱 React**：
  - 前端：`Taro 4` + React + TS + `Taroify` + `echarts-for-weixin`
- **如果你只想做极致轻量的微信原生小程序**：
  - 前端：微信原生 + TypeScript + `Tencent/tdesign-miniprogram` + `uCharts`
