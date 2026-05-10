# 护眼解决方案（Solutions）开发文档

## 1. 模块概述
该模块是“瞳心（Eye Care）”系统的核心业务组件，旨在通过智能任务管理、专家知识库及个性化建议，为用户提供全方位的视力保护方案。

### 核心子模块：
- **专家建议/知识库 (Advice)**：基于 AI 风险评估结果推送专业的护眼指南、百科知识及饮食建议。
- **健康任务定义 (Task Library)**：由管理员维护的任务模版库，支持每日打卡与挑战任务。
- **任务记录与看板 (Record)**：追踪用户每日任务完成进度，累计健康积分。

---

## 2. 业务逻辑与流程

### 2.1 智能建议推送流程
1. 系统根据传感器数据（光照、姿态、距离）或疲劳算法生成风险标签（`riskTag`）。
2. 前端根据当前风险标签调用 `/solutions/advice/risk/{tag}` 接口。
3. 后端返回匹配的专家建议，展示在“智能推荐”位。
4. 用户点击详情可触发 `actionUrl` 定义的行动逻辑（如跳转到监测页、打开 AI 聊天等）。

### 2.2 任务激励体系
1. **定义**：管理员在后台配置任务（目标值、奖励积分、是否自动同步）。
2. **执行**：
   - **手动任务**：用户在前端“任务看板”点击勾选完成。
   - **自动任务**：系统监测到用户行为（如户外时长达标）后，自动更新 `BizTaskRecord` 状态。
3. **结算**：任务完成后，系统累计用户积分，用于后续勋章或功能兑换。

---

## 3. 数据库设计 (Schema)

### 3.1 专家建议表 (`biz_expert_advice`)
| 字段名 | 类型 | 说明 | 约束 |
| :--- | :--- | :--- | :--- |
| `advice_id` | bigint | 建议 ID | PK, Auto Inc |
| `title` | varchar(255) | 标题 | Not Null |
| `category` | varchar(50) | 分类 (KNOWLEDGE/INTERVENTION/DIET) |  |
| `risk_tag` | varchar(50) | 关联风险标签 (LUX_LOW/POSTURE_BAD 等) | 用于匹配推送 |
| `summary` | varchar(500) | 摘要 | 列表展示用 |
| `content` | text | 正文内容 | 支持富文本/Markdown |
| `action_url` | varchar(255) | 行动链接 | 内部/外部跳转协议 |
| `view_count` | bigint | 阅读量 | 默认 0 |

### 3.2 健康任务定义表 (`biz_health_task`)
| 字段名 | 类型 | 说明 | 约束 |
| :--- | :--- | :--- | :--- |
| `task_id` | bigint | 任务 ID | PK |
| `task_name` | varchar(100) | 任务名称 |  |
| `task_type` | char(1) | 类型 (1:每日打卡, 2:挑战任务) |  |
| `target_value`| bigint | 目标数值 |  |
| `target_unit` | varchar(20) | 单位 (分钟/次) |  |
| `reward_points`| bigint | 奖励积分 |  |
| `icon_cls` | varchar(100) | 前端图标类名 | Element Plus Icon |
| `is_auto` | char(1) | 是否自动完成 (0:否, 1:是) |  |
| `status` | char(1) | 状态 (0:正常, 1:停用) |  |

### 3.3 任务记录表 (`biz_task_record`)
| 字段名 | 类型 | 说明 | 约束 |
| :--- | :--- | :--- | :--- |
| `record_id` | bigint | 记录 ID | PK |
| `member_id` | bigint | 用户/成员 ID |  |
| `task_id` | bigint | 关联任务 ID |  |
| `record_date` | date | 记录日期 |  |
| `current_value`| bigint | 当前进度值 |  |
| `is_completed`| char(1) | 是否完成 (0:未完成, 1:已完成) |  |

---

## 4. API 接口文档

### 4.1 专家建议 (Advice)
- **获取智能推荐**
  - URL: `GET /solutions/advice/risk/{riskTag}`
  - 说明: 返回与特定风险关联的建议列表。
- **CRUD 接口**
  - `GET /solutions/advice/list`: 分页查询。
  - `GET /solutions/advice/{id}`: 获取详情。
  - `POST /solutions/advice`: 发布新内容。
  - `PUT /solutions/advice`: 修改内容。
  - `DELETE /solutions/advice/{ids}`: 批量删除。

### 4.2 任务管理 (Task)
- `GET /solutions/task/list`: 获取任务库列表。
- `POST /solutions/task`: 创建任务模版。
- `PUT /solutions/task`: 更新任务配置。
- `DELETE /solutions/task/{ids}`: 删除任务。

---

## 5. 前端开发指南

### 5.1 关键组件说明
- **`Advice/index.vue`**: 
  - 使用 `el-tabs` 切换内容分类。
  - 使用 `listAdviceByRisk` 实现进入页面后的智能弹出推荐。
  - `handleAction(url)` 函数解析自定义协议：
    - `internal://` -> 内部路由跳转。
    - `ai://` -> 唤起 AI 助手。
    - `http://` -> 外部网页打开。

- **`Record/index.vue`**: 
  - 使用 `el-progress` 展示今日总进度。
  - 任务卡片主题色 (`theme-orange`, `theme-green` 等) 通过 `task.theme` 动态绑定。

- **`Task/index.vue`**: 
  - 管理员维护界面，支持图标选择器（预设 `Sunny`, `View`, `Bicycle` 等）。

### 5.2 权限标识 (Permi)
- `solutions:advice:add/edit/remove`: 知识库维护权限。
- `solutions:task:add/edit/remove`: 任务库配置权限。

---

## 6. 后续优化建议
1. **接口对接**: 目前 `Record` 页面（用户打卡看板）仍使用 mock 数据，需对接 `biz_task_record` 接口实现数据持久化。
2. **状态同步**: 自动同步任务 (`is_auto=1`) 需要配套的后端定时任务或传感器数据接收器来触发进度更新。
3. **阅读统计**: 建议在 `Advice` 详情查看时，后端异步累加 `view_count`。

