# 瞳心守护 - 家庭成员档案管理 PRD (产品需求文档)

## 1. 文档概览
| 版本 | 日期 | 作者 | 状态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| v1.0 | 2026-02-23 | Cascade | 草稿 | 初始版本 |

## 2. 项目背景
为了实现“学生视力健康全周期管理”，系统需要维护以家庭为单位的成员档案（家长/孩子）。档案成员信息是行为数据、健康报告、预警通知等功能的基础主体。

## 3. 产品目标
1. **统一成员主体**：为行为日志、健康报告、用眼监测等模块提供统一的 memberId 维度。
2. **标准档案管理**：支持成员信息的新增、编辑、查询与删除。
3. **数据导出**：支持将当前筛选条件下的成员列表导出为 Excel，便于运营及线下归档。

## 4. 功能需求

### 4.1 核心功能
1. **成员档案 CRUD**：
   - 新增、编辑、删除家庭成员档案记录。
   - 支持按成员姓名、学号/编号等条件查询。
2. **列表与详情**：
   - 分页展示成员档案列表，查看成员详细信息。
3. **导出能力**：
   - 按当前筛选条件将成员列表导出 Excel，包含关键信息字段。

### 4.2 权限要求
- **archives:member:list/query**：控制成员列表与详情查询权限。
- **archives:member:add/edit/remove/export**：控制新增、修改、删除和导出操作权限。

## 5. 验收标准
- 普通用户在有相应菜单/按钮权限时，能够完整执行新增、编辑、删除、导出的操作。
- 导出的 Excel 与列表查询结果字段保持一致。

# 瞳心守护 - 家庭成员档案管理 SDD (软件设计文档)

## 1. 文档信息
| 版本 | 日期 | 作者 | 状态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| v1.0 | 2026-02-23 | Cascade | 草稿 | 初始版本（接口清单/数据字典/权限/验收） |

## 2. 模块概述 (Overview)

### 2.1 模块定位
“家庭成员档案管理”用于维护系统中的成员主体（孩子/家长等），为后续的**用眼行为日志、健康日报/周报、AI 建议、风险预警**提供统一的主体维度（memberId）。

### 2.2 代码位置
- 前端页面：`front/src/views/archives/member/index.vue`
- 前端 API：`front/src/api/archives/member.js`
- 后端 Controller：`back/ruoyi-admin/src/main/java/com/ruoyi/archives/controller/SysMemberController.java`
- 后端 Domain：`back/ruoyi-admin/src/main/java/com/ruoyi/archives/domain/SysMember.java`

---

## 3. 功能设计 (Functional Design)

### 3.1 核心功能
1. **成员列表查询**：支持昵称关键字查询、分页。
2. **成员档案维护（CRUD）**：新增、编辑、删除成员。
3. **档案能力图谱展示（前端可视化）**：弹窗内雷达图展示五维护眼能力评估（演示/可扩展为真实指标）。

### 3.2 前端交互设计要点
页面：`front/src/views/archives/member/index.vue`

- **展示形态**：卡片网格（Grid Cards），成员卡片包含头像、性别徽章、年龄、视力状态标签、户外目标。
- **新增/编辑**：点击“添加新成员”或点击成员卡片打开弹窗（左右分栏 Dashboard）。
- **弹窗左侧**：雷达图（ECharts radar）+ AI 摘要（文案）。
- **弹窗右侧**：成员基础档案表单（昵称、性别、生日/年龄、视力状态、户外目标、备注）。
- **删除**：删除前二次确认（高危操作）。

> 备注：当前页面实现中 `getList()` 使用静态模拟数据（setTimeout），用于演示与 UI 验证。生产态应替换为 `listMember()` / `addMember()` / `updateMember()` / `delMember()` 调用。

---

## 4. 数据模型设计 (Data Model)

### 4.1 SysMember 数据字典
来源：`back/ruoyi-admin/src/main/java/com/ruoyi/archives/domain/SysMember.java`

| 字段 | 类型 | 约束/枚举 | 含义 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| memberId | Long | PK | 成员ID | 家庭成员主键 |
| familyId | Long | 可空 | 所属家庭ID | 用于家庭维度归属 |
| nickname | String | 必填 | 昵称 | 前端主要展示字段 |
| age | Long | 1..18（建议） | 年龄 | 当前实现直接存储，便于展示 |
| birthDate | Date | yyyy-MM-dd | 出生日期 | 可用于每年自动更新年龄 |
| avatar | String | URL/Path | 头像 | 可为 OSS/本地路径 |
| gender | String | 0男/1女/2未知 | 性别 | 前端用于 UI 风格/徽章 |
| glassesStatus | String | 0无/1近视/2远视 | 佩戴眼镜状态 | 业务口径可扩展（散光等） |
| targetOutdoorDuration | Long | 分钟 | 每日户外目标（分钟） | 默认建议 120min |
| remark | String | 可空 | 医学备注 | 过敏史/病史/注意事项 |
| createTime/updateTime | Date | - | 创建/更新时间 | BaseEntity 继承字段 |

---

## 5. 接口契约 (API Contract)

### 5.1 前端 API（archives/member.js）

| 方法 | 路径 | HTTP | 入参 | 出参 | 说明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| listMember | `/archives/member/list` | GET | query（分页+条件） | TableDataInfo | 查询成员列表 |
| getMember | `/archives/member/{memberId}` | GET | memberId | AjaxResult(data) | 成员详情 |
| addMember | `/archives/member` | POST | SysMember | AjaxResult | 新增成员 |
| updateMember | `/archives/member` | PUT | SysMember | AjaxResult | 修改成员 |
| delMember | `/archives/member/{memberId}` | DELETE | memberId | AjaxResult | 删除成员（前端实现为单删） |

### 5.2 后端 Controller（SysMemberController）

| 接口 | 方法 | 权限 | 说明 |
| :--- | :--- | :--- | :--- |
| `/archives/member/list` | GET | archives:member:list | 列表查询（分页） |
| `/archives/member/export` | POST | archives:member:export | 导出 Excel |
| `/archives/member/{memberId}` | GET | archives:member:query | 详情查询 |
| `/archives/member` | POST | archives:member:add | 新增 |
| `/archives/member` | PUT | archives:member:edit | 修改 |
| `/archives/member/{memberIds}` | DELETE | archives:member:remove | 批量删除（后端支持数组） |

> 协议差异说明：后端删除接口为批量 `memberIds[]`，而前端 API `delMember(memberId)` 以单个 memberId 调用；在实际调用时应保证后端路由接受单值也能绑定为数组，或调整前端删除 API 使其传数组（推荐）。

---

## 6. 权限与安全设计 (Security)

### 6.1 权限点（RBAC）
| 权限标识 | 含义 |
| :--- | :--- |
| archives:member:list | 列表查询 |
| archives:member:query | 详情查询 |
| archives:member:add | 新增 |
| archives:member:edit | 修改 |
| archives:member:remove | 删除 |
| archives:member:export | 导出 |

### 6.2 数据隔离建议
当前 controller 直接查询 `selectSysMemberList(sysMember)`，未看到对登录用户/家庭归属的强制过滤。

建议在 service/controller 增加：
- 依据当前登录用户绑定 familyId
- 非管理员仅允许访问本人家庭的成员记录

---

## 7. 异常处理与校验 (Validation)
- 前端表单校验：nickname、gender、age 必填。
- 后端建议补充：
  - nickname 长度限制
  - gender/glassesStatus 枚举校验
  - targetOutdoorDuration 合法区间（例如 0~300）

---

## 8. 验收用例 (Acceptance Test Cases)

| 编号 | 场景 | 操作步骤 | 预期结果 |
| :--- | :--- | :--- | :--- |
| AM-01 | 列表查询 | 进入页面 | 正常加载成员列表（分页/卡片） |
| AM-02 | 关键词查询 | 输入昵称关键字并搜索 | 列表按昵称过滤 |
| AM-03 | 新增成员 | 点击添加 → 填写表单 → 保存 | 新成员出现在列表中；可再次打开查看详情 |
| AM-04 | 修改成员 | 点击成员卡片 → 修改字段 → 保存 | 成员信息更新；刷新仍保留 |
| AM-05 | 删除成员 | 点击删除 → 二次确认 | 成员被删除；列表刷新减少 |
| AM-06 | 权限控制 | 无删除权限用户登录 | 删除按钮不可见或操作被拒绝 |
| AM-07 | 导出 | 点击导出（若页面提供） | 下载 Excel，字段齐全 |

---

## 9. 非功能性要求 (NFR)
- **可用性**：表单保存失败需提示原因（网络/权限/校验）。
- **性能**：列表分页（pageSize=12）下 1s 内完成响应（内网典型）。
- **可维护性**：建议将“能力图谱”雷达图数据与后端真实指标打通（例如来自健康日报/行为日志的聚合）。
