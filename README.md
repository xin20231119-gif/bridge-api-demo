# 桥梁病害整治方案生成器 — 接口教学 Demo

> 这是一个用于教学"什么是接口（API）"的真实前后端项目。
> 主题：桥梁病害整治方案生成器。前端选参数 → 调后端接口 → 后端串联知识库/历史检测/Claude AI → 返回五段式报告。

---

## 项目结构

```
bridge-api-demo/
├── backend/
│   ├── main.py                     # FastAPI 入口，CORS 配置
│   ├── models.py                   # Pydantic 请求/响应模型
│   ├── routers/
│   │   └── generate.py             # POST /api/generate-plan 路由
│   ├── services/
│   │   ├── knowledge.py            # 知识库查询服务
│   │   ├── history.py              # 历史检测查询服务
│   │   ├── ai_generator.py         # Claude API 调用服务
│   │   └── scoring.py              # 权重计算与评分服务
│   └── data/
│       ├── knowledge_base.json     # 维修方法 mock 数据
│       └── inspection_history.json # 各桥历年检测 mock 数据
├── frontend/
│   └── index.html                  # 单页面应用（⚠️ 尚未完成）
├── .env.example                    # ANTHROPIC_API_KEY 示例
├── requirements.txt
├── start.sh                        # 一键启动后端脚本
└── README.md
```

---

## 启动方式

### 1. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入真实的 ANTHROPIC_API_KEY
```

### 2. 安装依赖

```bash
pip3 install -r requirements.txt
```

### 3. 启动后端

```bash
./start.sh
# 或手动：cd backend && python3 -m uvicorn main:app --reload --port 8000
```

### 4. 打开前端

用浏览器直接打开 `frontend/index.html`（完成后）

### 5. 查看 API 文档

访问 http://localhost:8000/docs

---

## 核心接口

### POST /api/generate-plan

**请求体：**
```json
{
  "bridge_id": "BJ-2041",
  "bridge_name": "G320跨河大桥",
  "structure_type": "连续梁桥",
  "defects": ["裂缝", "混凝土剥落"],
  "locations": ["主梁"],
  "severity": "二类",
  "params": {
    "budget": "5万以内",
    "safety": "高于规范20%",
    "traffic": "天窗内完成",
    "duration": "1个月内",
    "durability": "中期（5-10年）",
    "season": "全年可施工"
  }
}
```

**响应体（五段式报告）：**
```json
{
  "status": "success",
  "bridge_id": "BJ-2041",
  "bridge_name": "G320跨河大桥",
  "history": [...],           // ① 历年整治记录
  "trend_warning": "...",
  "cause_analysis": {...},    // ② 病害成因分析
  "plans": [...],             // ③ 整治方案详述（1-3个）
  "comparison": [...],        // ④ 方案对比表
  "weights": {...},           // 动态权重
  "scored_plans": [...],      // ⑤ 评分体系
  "recommendation": {...}     // 最终推荐
}
```

---

## 实现计划 & 进度

| # | 任务 | 状态 | 说明 |
|---|------|------|------|
| 1 | 写实现计划文档 | ✅ 完成 | `docs/superpowers/plans/2026-06-06-bridge-api-demo.md` |
| 2 | 搭建项目脚手架 | ✅ 完成 | 目录结构、requirements.txt、start.sh |
| 3 | 写 mock 数据文件 | ✅ 完成 | knowledge_base.json + inspection_history.json |
| 4 | 实现后端 FastAPI | ✅ 完成 | models + 4个服务 + 路由 + main，服务层已本地验证 |
| 5 | **实现前端 index.html** | ✅ 完成 | 基于 demo-mockup-v3.html 扩展，含真实 API 调用 + 五段式报告渲染 |
| 6 | 端到端测试 & 验收 | ✅ 完成 | 浏览器全流程验证通过（桥梁联动、JSON预览、API调用、报告渲染） |

---

## 前端待实现内容（Task 5 明细）

基于已有的 `demo-mockup-v3.html` 样式，需要在 `frontend/index.html` 中补充：

1. **JS 收集表单数据** — 读取选中的桥梁、病害部位、病害类型、严重程度、6个参数
2. **右侧 JSON 预览实时更新** — 表单变化时同步刷新暗色代码块内容
3. **fetch POST /api/generate-plan** — 点击"生成整治方案"按钮触发
4. **Loading 动画** — 按钮禁用 + 右侧面板逐步显示（知识库✓ → 历史检测✓ → AI生成中…）
5. **五段式报告渲染**：
   - ① 历年整治情况表格 + 趋势提示
   - ② 病害成因分析（三列卡片）
   - ③ 整治方案详述（1-3个方案卡片，含优缺点、费用工期）
   - ④ 方案对比表格（星级评分 ★★★★★）
   - ⑤ 评分体系 + 权重展示 + 推荐方案高亮
6. **输出区初始隐藏**，生成成功后平滑出现

---

## 教学场景说明

本项目用于一个晚上的接口教学（约2.5小时）：

- **阶段一（45分钟）**：可视化讲解接口概念（什么是请求/响应/端点/JSON）
- **阶段二（75分钟）**：操作真实 Demo，体验从填表单到看报告的全过程
- **阶段三（30分钟）**：打开浏览器 F12 → Network 面板，亲眼看接口数据

**教学要点：** 选不同参数 → 权重变化 → 推荐方案不同，直观感受"参数就是接口的入参"

---

## Mock 数据说明

### 5座模拟桥梁

| 编号 | 名称 | 线路 | 类型 | 建成年份 |
|------|------|------|------|---------|
| BJ-2041 | G320跨河大桥 | G320国道 | 连续梁桥 | 2003 |
| ZH-1082 | 京广铁路赵河特大桥 | 京广铁路 | 预应力混凝土连续梁 | 1998 |
| NJ-0338 | 南环路立交桥 | 南环快速路 | 简支梁桥 | 2009 |
| YH-0567 | 运河大桥 | 省道S201 | 拱桥 | 1995 |
| BR-2209 | 滨河路高架桥 | 城市快速路 | 钢箱梁桥 | 2015 |

### 知识库病害类型

裂缝 / 混凝土剥落 / 钢筋锈蚀 / 渗水 / 沉降变形（每类2个维修方法）

---

*设计文档：`docs/superpowers/specs/2026-06-06-bridge-api-teaching-demo-design.md`*
*实现计划：`docs/superpowers/plans/2026-06-06-bridge-api-demo.md`*
