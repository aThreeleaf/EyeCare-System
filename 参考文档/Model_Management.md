# 瞳心守护 - AI模型管理系统 PRD (产品需求文档)

## 1. 文档概览
| 版本 | 日期 | 作者 | 状态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| v1.0 | 2026-02-23 | Cascade | 草稿 | 初始版本 |

## 2. 项目背景
随着 AI 算法的不断迭代，系统需要支持多种检测模型（YOLO, Pose, Obb 等）的灵活管理与切换。为了降低部署难度，系统需提供模型文件的远程获取与热加载能力。

## 3. 产品目标
1. **模型生命周期管理**：实现 AI 模型的注册、版本控制、参数配置及开关逻辑。
2. **多模式分发**：支持本地手动上传模型文件及通过终端 URL 远程下载落盘。
3. **参数化推理**：为每个模型预设置信度、IOU、输入尺寸等超参数，解耦算法逻辑与业务配置。

## 4. 功能需求

### 4.1 核心功能模块
1. **模型配置管理 (CRUD)**：
   - 基础信息：模型名称、唯一编码、版本号、算法类型（YOLO/Pose等）。
   - 推理超参：Conf Threshold（置信度）、IOU Threshold、Img Size（推理尺寸）。
2. **模型文件获取 (Distribution)**：
   - **本地上传模式**：支持 `.pt`, `.onnx` 等格式文件直接上传至服务器。
   - **远程下载模式**：输入下载 URL，由服务器后台拉取并存储到指定算法目录（python_alg/models）。
3. **文件更新与同步**：
   - 支持对已有模型记录进行文件覆盖更新，自动维护磁盘文件与数据库路径一致性。
4. **模型状态控制**：
   - 启用/停用开关，控制前端在监测工作台下拉框中的可见性。

### 4.2 业务规则
- **唯一性**：模型编码 + 版本号构成复合唯一索引，防止文件覆盖冲突。
- **文件限制**：上传/下载单文件上限 50MB，防止磁盘空间爆满或恶意攻击。
- **落盘规范**：文件命名采用 `{model_code}_{version}{ext}` 格式，存储于算法服务的 `models/` 目录下。

## 5. 验收标准
- 模型记录新增后，在 `python_alg/models` 目录下能实时查看到对应的 `.pt` 文件。
- 监测工作台切换模型后，推理结果应能根据该模型配置的 `confThreshold` 进行过滤。
- 远程下载过程中，UI 应给出“下载中”友好提示，下载完成后状态变为“已就绪”。


# 瞳心守护 - AI模型管理系统 SDD (软件设计文档)

## 1. 文档信息
| 版本 | 日期 | 作者 | 状态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| v1.0 | 2026-02-23 | Cascade | 草稿 | 初始版本 |

## 2. 总体架构与设计目标

### 2.1 模块定位
“模型管理”模块用于维护 AI 推理服务可用的模型元数据（名称/编码/版本/类型/推理阈值等）以及模型权重文件的分发与落盘，支撑监测工作台的**模型选择与热切换**能力。

### 2.2 组件划分
- **前端（RuoYi-Vue / Element Plus）**
  - 页面：`front/src/views/detection/model/index.vue`
  - API：`front/src/api/detection/model.js`
  - 功能：模型列表查询、增删改、上传模型文件、远程下载模型、更新文件。

- **后端（Spring Boot / RuoYi Admin）**
  - Controller：`com/ruoyi/detection/controller/BizAiModelController.java`
  - Domain：`com/ruoyi/detection/domain/BizAiModel.java`
  - 功能：CRUD + 文件落盘 + 远程下载 + 文件更新。

- **算法服务（FastAPI / Ultralytics）**
  - 模型目录：`python_alg/models/`
  - 加载机制：`python_alg/service/inference.py::get_model()` 与 `list_local_models()`
  - 热切换：`python_alg/main.py::POST /model/switch`（按 model_name 切换/预热模型）。

> 关键设计点：Java 后端模型文件保存目录与 Python 算法服务模型目录保持一致，从而实现“落盘即生效”。当前实现中目录硬编码为 `D:/Test/ruoyi/txsh/python_alg/models`。

---

## 3. 核心业务流程（全链路打通）

### 3.1 模型新增 - 本地上传链路
1. 前端在“新增模型”对话框选择 **本地上传**
2. 前端调用 `POST /detection/model/upload`（multipart/form-data）
   - `model`：JSON（BizAiModel）
   - `file`：模型权重文件
3. Java 后端执行：
   - 唯一性校验：`modelCode + modelVersion`
   - 文件落盘：`{MODEL_BASE_DIR}/{modelCode}_{modelVersion}.{ext}`
   - 写库：BizAiModel（含 filePath）
4. Python 算法服务在下一次 `/models` 或 `/model/switch` 时可识别新文件（`list_local_models()` 扫描目录）

### 3.2 模型新增 - 远程下载落盘链路
1. 前端选择 **远程下载**，输入 `downloadUrl`
2. 前端调用 `POST /detection/model/downloadAndSave`
3. Java 后端执行：
   - 校验 URL、文件大小（>50MB 中止）
   - 通过 `URLConnection` 流式下载写入 models 目录
   - 写库：BizAiModel（含 filePath）
4. 前端提示“后台下载中”，刷新列表后展示“文件已就绪”

### 3.3 模型文件更新链路
1. 前端在列表行点击“文件”，选择新文件
2. 调用 `POST /detection/model/updateFile/{modelId}`
3. Java 后端覆盖写入 `{modelCode}_{modelVersion}.{ext}` 并更新 filePath

### 3.4 推理工作台模型切换（关联链路）
1. 工作台从 Java `GET /detection/model/list?isActive=1` 拉取可用模型
2. 用户选择模型后，前端调用 Python：`POST /model/switch?model_name={modelCode}`
3. Python 侧：
   - 校验模型文件存在于 `python_alg/models`
   - `get_model(model_name)` 完成缓存与 warmup

---

## 4. 数据模型（BizAiModel 数据字典）
来源：`back/ruoyi-admin/src/main/java/com/ruoyi/detection/domain/BizAiModel.java`

| 字段 | 类型 | 约束/枚举 | 含义 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| modelId | Long | PK | 模型ID | 数据库主键 |
| modelName | String | 必填 | 模型名称 | 展示名称 |
| modelCode | String | 必填 | 模型编码 | 推理服务识别模型名（建议与文件名一致） |
| modelVersion | String | 必填 | 版本号 | 用于版本管理与命名 |
| modelType | String | YOLO/ResNet/MobileNet | 算法类型 | 用于筛选与展示 |
| filePath | String | 可空 | 权重文件路径 | 指向 `python_alg/models` 下落盘文件 |
| description | String | 可空 | 描述 | 模型用途说明 |
| isActive | String | 0/1 | 是否启用 | 1=启用，影响下拉可见 |
| confThreshold | BigDecimal | 0..1 | 置信度阈值 | 供推理过滤/前端展示 |
| iouThreshold | BigDecimal | 0..1 | IOU 阈值 | 供推理配置 |
| nmsThreshold | BigDecimal | 0..1 | NMS 阈值 | 供推理配置 |
| imgSize | Integer | 320..2048 | 输入尺寸 | 推理 resize 尺寸 |
| downloadUrl | String | URL | 远程下载地址 | 用于 downloadAndSave |

---

## 5. 接口契约（后端 REST API）

| 模块 | 接口 | 方法 | 入参 | 出参 | 权限 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 列表 | `/detection/model/list` | GET | pageNum/pageSize/modelName/modelCode/isActive | TableDataInfo | detection:model:list |
| 详情 | `/detection/model/{modelId}` | GET | modelId | AjaxResult(data) | detection:model:query |
| 新增 | `/detection/model` | POST | BizAiModel | AjaxResult | detection:model:add |
| 修改 | `/detection/model` | PUT | BizAiModel | AjaxResult | detection:model:edit |
| 删除 | `/detection/model/{modelIds}` | DELETE | modelIds[] | AjaxResult | detection:model:remove |
| 上传新增 | `/detection/model/upload` | POST | multipart(model,file) | AjaxResult | detection:model:add |
| 远程下载新增 | `/detection/model/downloadAndSave` | POST | BizAiModel(downloadUrl必填) | AjaxResult | detection:model:add |
| 更新文件 | `/detection/model/updateFile/{modelId}` | POST | multipart(file) | AjaxResult | detection:model:edit |

---

## 6. 非功能性设计（安全/可靠性/可维护性）

### 6.1 文件安全
- 文件大小限制：50MB
- 仅保存到固定目录（建议后续配置化 + 白名单后缀校验）

### 6.2 一致性与可追溯
- 使用 `modelCode + modelVersion` 作为文件命名与唯一性约束，避免覆盖冲突

### 6.3 可维护性建议（后续优化）
1. **MODEL_BASE_DIR 配置化**：从 application.yml 注入，避免环境迁移问题。
2. **后缀白名单**：仅允许 `.pt/.onnx/.engine` 等；并校验 content-type。
3. **下载异步化**：当前为同步下载；建议引入异步任务与进度查询。

---

## 7. 验收用例（Acceptance）
| 编号 | 场景 | 操作 | 期望 |
| :--- | :--- | :--- | :--- |
| MM-01 | 新增-上传 | 新增模型并上传 pt | DB 写入 + models 目录出现文件 + 列表显示“已就绪” |
| MM-02 | 新增-远程下载 | 输入 URL 下载 | 文件成功落盘 + DB filePath 更新 |
| MM-03 | 更新文件 | 对已有模型更新文件 | 文件覆盖写入成功 + filePath 更新 |
| MM-04 | 工作台切换 | 在监测工作台选择该模型 | Python `/model/switch` 成功并 warmup；推理使用新模型 |

