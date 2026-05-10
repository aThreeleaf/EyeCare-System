# 瞳心守护 - 异常事件监测系统 PRD (产品需求文档)

## 1. 文档概览
| 版本 | 日期 | 作者 | 状态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| v1.0 | 2026-02-23 | Cascade | 草稿 | 初始版本 |

## 2. 项目背景
在数字化学习与办公普及的背景下，长时间错误的坐姿和不良的光环境是导致视力下降（近视）和颈椎疾患的核心诱因。本系统旨在通过 AI 计算机视觉技术，实时监测并纠正用户的用眼行为。

## 3. 产品目标
1. **实时干预**：通过摄像头实时发现并提醒视距过近或坐姿扭曲。
2. **环境预警**：自动感知环境亮度与频闪，确保护眼光照。
3. **数据复盘**：记录完整监测会话，支持视频回放与时序指标分析。
4. **智能诊断**：基于全量数据生成 AI 专家建议，辅助行为矫正。

## 4. 业务范围
本系统涵盖“实时工作台”与“异步文件分析”两大业务场景：
- **实时监测**：端侧实时帧处理、违规事件即时上报、实时曲线绘制。
- **文件分析**：支持历史视频/图片上传，进行离线深度检测与风险评估。

## 5. 功能需求

### 5.1 异常事件标准定义 (Core Definitions)
系统针对以下四类维度定义“异常事件”：

| 维度 | 指标名称 | 正常范围 | 异常触发阈值 (典型值) | 异常定义描述 |
| :--- | :--- | :--- | :--- | :--- |
| **视距** | 距离 (Distance) | >= 33cm | < 30cm (持续3帧) | 眼睛距离屏幕或书本过近，易导致睫状肌疲劳。 |
| **坐姿** | 头倾角 (Head Tilt) | < 10° | > 15° | 头部左右倾斜，长期导致脊柱侧弯或斜视。 |
| **坐姿** | 肩平衡 (Shoulder) | < 5° | > 10° | 左右肩膀高度不一致，反映侧着身子或高低肩。 |
| **光照** | 照度 (Lux) | 300-800 Lux | < 300 或 > 1200 | 环境过暗或过亮（眩光）均不利于视力保护。 |
| **频闪** | 频闪指数 (SVM) | < 0.05 | > 0.1 | 光源存在可察觉或不可察觉的波动（波动深度过大）。 |

### 5.2 核心功能模块
1. **智能监测工作台**：
   - 支持“综合检测”、“视距监测”、“坐姿矫正”三种模式切换。
   - 支持 AI 模型热切换（yolov8, yolov11, pose 等）。
   - 实时 OSD 标注：在视频流上实时绘制骨架、人脸框及距离标签。
2. **实时指标监控**：
   - 动态 ECharts 曲线：展示 Lux、Distance、Pose Score 等时序数据。
   - 指标卡片：高亮展示当前数值，异常时颜色预警（红/黄）。
3. **事件提醒与记录**：
   - 违规时触发浏览器通知（Notification）。
   - 自动抓拍违规瞬间 Base64 图像并上传至服务器。
4. **视频回放与导出**：
   - 会话结束后可查看带 AI 标注的录制视频。
   - 支持将监测期间的所有指标数据导出为 Excel 或 PDF 报告。
5. **AI 专家建议**：
   - 结合 LLM（大语言模型）对会话统计数据（平均光照、违规频率）进行语义分析，给出个性化改善方案。

## 6. 用户故事 (User Stories)
- **学生/家长**：希望在写作业时有“AI 老师”提醒坐姿，并在结束后看到一份详细的视力健康周报。
- **上班族**：希望在电脑前办公时，如果环境光太暗，系统能提醒我开灯。
- **学校管理人员**：希望通过上传教室监控视频，批量分析学生群体的整体坐姿达标情况。

## 7. 非功能需求
- **延迟控制**：实时模式下，端到端推理时延应控制在 200ms 以内（或 5FPS 以上）。
- **稳定性**：算法服务应具备背压控制，在高负载下优先保住最新帧，舍弃过期帧。
- **隐私保护**：所有实时视频流仅在内存中处理，除非触发违规抓拍或用户主动开启录制，否则不落地。



1. 模块定位与目标（业务与技术视角）
模块名称：异常事件监测工作台（坐姿 / 视距 / 综合）
核心目标：以“端侧采集 + 实时推理 + 事件归档 + 指标时序化 + 回放复盘 + 智能建议”的闭环方式，对用户用眼行为与环境风险进行可视化监测与干预。
从代码实现看，本模块并非单点功能，而是一个典型的跨端全链路 AI 业务：
前端工作台：实时摄像头采集、上传分析、曲线指标、事件触发、回放、导出
Java 后端（RuoYi）：会话/任务/事件/指标入库、权限隔离、OSS 文件管理、会话结束建议生成
Python 算法服务（FastAPI）：实时帧推理、文件推理、模型热切换、背压控制与丢帧策略、指标计算
2. 功能说明（面向产品/验收的功能描述）
2.1 实时监测（Live Monitoring）
前端页面：front/src/views/detection/event/index.vue
能力点（代码已实现）：
实时视频采集：浏览器 getUserMedia 获取摄像头流；前端以固定分辨率截图（640宽，JPEG 0.6）形成推理输入。
检测模式切换（Detect Mode）：
ALL：综合检测（环境光 + 视距 + 姿态评分）
DISTANCE：视距监测（重点展示距离曲线与阈值线）
POSTURE：坐姿矫正（重点展示塌陷角、肩部平衡、体态评分）
模型切换：通过“模型选择下拉框”触发 Python 服务 /model/switch 热切换。
实时指标曲线（ECharts）：按模式动态组织 series，展示：
光照 Lux、均匀度、色温
视距 cm（含 30cm 警戒线）
姿态相关：塌陷角（或头倾角）、肩部不平衡、体态评分
异常事件触发（规则引擎）：
连续违规计数 violationThreshold = 3
事件冷却时间 eventCooldown = 10s
事件类型：BAD_POSTURE / CLOSE_DISTANCE
触发后调用后端事件入库（createEvent）
会话级指标上报（Telemetry）：
以缓冲队列 + 节流方式（约 200ms/批 或 >=5点）上报
支持回放时曲线复现与视频时间轴联动
回放录制与云端保存（Replay Video）：
前端 MediaRecorder 录制“叠加标注层后的画面”（video/canvas合成流）
停止监测后上传到后端 /detection/session/upload/{sessionId}，后端存 OSS 并写回 replayVideoUrl
会话结束 AI/规则建议：
前端 endSession({ sessionId, ...metrics })
后端生成 suggestion 返回，页面右侧展示“AI 会话建议”
2.2 文件上传检测（Upload Analysis）
能力点（代码已实现）：
文件上传：el-upload 上传到 RuoYi /common/upload（dev 代理 /dev-api）
任务化处理：
前端创建任务 addTask({ originalUrl, modelCode, modelId })
提交任务 submitTask(taskId)
轮询 getTask(taskId) 获取状态与结果（3s/次）
结果预览：
视频：展示处理后视频 processedUrl
图片：展示处理后图片或封面 coverUrl
通过 /common/oss/getPresignedUrl 获取带签名可访问链接
智能诊断报告：风险等级（安全/警告/危险）+ diagnosisResult 专家建议（页面右侧）
2.3 历史记录（History）
实时监测历史：会话维度 listSession
文件分析历史：任务维度 listTask
支持预览、删除、分页
表格内“关键指标/诊断结论”字段已做前端字段兼容与归一（avgLux / avgDistanceCm / poseScore / riskLevel / diagnosisResult）
2.4 回放预览（Replay Preview）
Live 回放：展示回放视频 + 拉取 telemetry 曲线 listTelemetry(sessionId)
视频播放时间 timeupdate 与曲线轴指示联动（使用 dispatchAction(showAxisPointer)，避免 tooltip 递归栈问题）
支持导出：
Excel 导出：前端 xlsx 将 telemetry 序列导出
PDF 导出：前端 jspdf 将 ECharts 渲染为图片写入 PDF
3. 全链路打通（端到端架构与时序）
建议你在文档中用“链路/时序”语言描述，体现专业性：数据流、控制流、存储流三条线。
3.1 实时监测链路（Live）
采集层（Browser Capture）
摄像头流 → 定时截图（JPEG Base64）→ 推理请求
推理层（Python FastAPI Inference）
POST /analyze/frame?model_name=xxx&detect_mode=xxx
LIGHT：纯 OpenCV 指标（低延迟路径）
DISTANCE/POSTURE/ALL：YOLO/pose 推理 + 指标计算
内置背压：超载时返回 status=dropped，前端自适应加大间隔
事件层（Rule-based Event Trigger）
前端基于连续帧结果执行轻量规则：
视距 < 30cm
坐姿异常（倾斜角/肩部倾斜阈值）
达到阈值 → 调用后端事件入库（/detection/event）
时序化指标层（Telemetry Buffering）
前端将每帧指标写入缓冲 → 节流批量上报后端 reportTelemetry → DB
归档层（Session & Replay）
会话开始：startSession
会话结束：endSession 写入统计、生成建议
回放视频：MediaRecorder 录制并上传 → OSS → 写回会话表
展示层（UI & Replay）
实时：ECharts + 指标卡片
回放：视频签名链接 + telemetry 曲线联动
导出：Excel/PDF
3.2 文件检测链路（Upload）
上传到 Java 后端（文件存储/OSS）拿到 originalUrl
创建任务（Task）并提交（Submit）
Java 后端调度调用 Python POST /analyze/file（从 URL 拉取文件、本地处理、输出处理结果路径 + summary）
Java 后端将处理结果上传 OSS，写回任务表（processedUrl/coverUrl/riskLevel/diagnosisResult）
前端轮询任务状态并展示结果
4. 算法设计（从工程角度解释“怎么做出来的”）
算法服务入口：python_alg/main.py
核心推理逻辑：python_alg/service/inference.py
4.1 服务化形态与接口协议
服务框架：FastAPI + Uvicorn
核心接口：
GET /models：本地 .pt 模型列表
POST /model/switch：模型热切换（含虚拟模型）
POST /analyze/frame：实时单帧分析（Base64 → CV2 Mat）
POST /analyze/file：对远程媒体文件进行分析（视频逐帧/图片单帧）
4.2 并发控制与背压（Real-time Backpressure）
在 main.py 对 YOLO 模式设置：
MAX_CONCURRENT_FRAMES = 1
MAX_QUEUE_SIZE = 1
当系统负载高时返回：
{"status":"dropped","reason":"busy"}
这是典型的实时系统“以稳定性优先”的丢帧策略：宁可跳帧，也不允许推理堆积导致端到端延迟爆炸，保证 UI 反馈及时性。
4.3 指标体系与计算方法
4.3.1 光环境指标（OpenCV 快路径）
_calculate_advanced_light_metrics(image) 产出：
lux_value：灰度均值映射到 0–1200 lux（工程近似标定）
uniformity_score：灰度标准差（反映照度空间均匀性）
color_temp：B/R 通道比值估计色温（启发式）
svm_index：基于 DC/AC 分离的“类频闪指数”（EMA 低通 + 残差 RMS / DC）
特点：不依赖 YOLO，目标执行时间 < 5ms，用于低延迟与弱算力场景。
4.3.2 视距估计（Vision-based Distance Estimation）
在 YOLO 框检测到 person/face 时，通过针孔相机模型近似：
d
i
s
t
a
n
c
e
≈
R
E
A
L
_
F
A
C
E
_
W
I
D
T
H
_
C
M
⋅
F
O
C
A
L
_
L
E
N
G
T
H
b
o
x
_
w
i
d
t
h
distance≈ 
box_width
REAL_FACE_WIDTH_CM⋅FOCAL_LENGTH
​
 
REAL_FACE_WIDTH_CM 视为“人脸真实宽度”先验
FOCAL_LENGTH 为系统标定/经验参数
安全阈值：30cm（前端与图表 markLine 统一）
并额外实现了工程补丁：当姿态极端导致检测框不可靠时设置：
distance_valid = False
distance_cm = 0
不再触发 close-distance 告警
这属于质量门控（Quality Gate）设计，避免误报。
4.3.3 坐姿/姿态指标（Pose-based Posture Analytics）
当模型输出 keypoints 时计算：
头部倾斜角：左右眼连线斜率 atan2(dy, dx) 转角度
肩部倾斜角：左右肩连线斜率
颈部前倾/塌陷角（实现为鼻尖到肩中点的角度近似）
不良坐姿判定阈值（当前实现）：
head_tilt > 15° 或 shoulder_tilt > 10° → bad_posture
极端姿态（例如 head_tilt>25° 或 shoulder_tilt>20°）→ 距离结果判为无效
4.4 文件分析风险评估（Batch Risk Scoring）
process_media_file() 对视频逐帧累积统计：
avg_lux / avg_distance / bad_posture_count 等 summary
风险等级：
bad_posture 占比 > 30% → High
bad_posture > 0 → Medium
else → Low
这是“可解释的规则风险模型”，适合在开发文档中强调：透明、可审计、易调参。
5. 后端（Java/RuoYi）关键落点（文档要点）
以 BizMonitorSessionController / BizMonitorSessionServiceImpl 为代表，你可以在文档中这样专业提炼：
权限隔离：非管理员只能查询/操作自己的 session（SecurityUtils.getUserId()）
回放视频存储：/detection/session/upload/{sessionId}
校验 session 是否存在 + 归属校验
校验文件类型
上传 OSS（AliOssUtil.upload）
回写 replayVideoUrl
会话结束建议生成（AI + 规则兜底）：
endSession() 写入统计数据、计算会话时长，并生成 suggestion
优先尝试 LangChain4j / OpenAI 兼容模型生成（配置存在时）
失败则走规则建议 buildSessionSuggestion()
这体现了生产可用的降级策略（Graceful Degradation）。
6. 建议你在开发文档采用的“专业结构模板”
你可以按下面章节直接写（更像正式研发文档/设计说明）：
背景与目标（Problem Statement / Scope）
总体架构（前端-后端-算法服务，模块图）
核心业务流程（Live 时序、Upload 时序）
数据模型（Session / Telemetry / Event / Task 的字段与关系）
接口设计（REST API、参数、返回、错误码、鉴权）
算法设计
模型管理与切换
指标体系与计算公式
异常判定规则与抑制策略（阈值、冷却、连续帧）
性能与背压（dropped 策略）
回放与导出设计（telemetry 对齐、Excel/PDF）
非功能性指标（时延、吞吐、可观测性、容错、降级）
风险点与优化方向（标定、误报、光照映射、距离估计稳定性


# 瞳心守护 - 异常事件监测系统 SDD (软件设计文档)

## 1. 文档信息
| 版本 | 日期 | 作者 | 状态 |
| :--- | :--- | :--- | :--- |
| v1.0 | 2026-02-23 | Cascade | 草稿 |

## 2. 总体架构设计 (High-Level Architecture)

### 2.1 组件划分
系统采用“前端工作台 + Java 业务中台 + Python 推理服务”的三层架构：

1. **前端（RuoYi-Vue / Element Plus / ECharts）**
   - 页面：`front/src/views/detection/event/index.vue`
   - API：`front/src/api/detection/*.js`
   - 职责：采集、可视化、事件触发（轻规则）、回放预览、导出

2. **后端（Spring Boot / RuoYi Admin）**
   - 代码：`back/ruoyi-admin/src/main/java/com/ruoyi/detection/**`
   - 职责：会话/任务/事件/指标持久化，权限控制，OSS 文件管理，建议生成

3. **算法服务（FastAPI / OpenCV / Ultralytics YOLO）**
   - 代码：`python_alg/main.py`, `python_alg/service/inference.py`
   - 职责：实时帧推理、文件推理、模型管理、指标计算、背压控制

### 2.2 数据流与控制流概览
- **控制流**：前端 →（REST）→ Java →（HTTP）→ Python（文件分析时）
- **数据流**：视频帧 Base64（实时）/ OSS URL（文件） → 指标 JSON → DB/OSS → 前端展示

> 说明：实时帧推理由前端直接调用 Python 服务（减少链路延迟），会话/事件/指标等业务数据由 Java 后端统一落库与鉴权。

---

## 3. 核心时序设计 (Sequence Design)

### 3.1 实时监测（Live）时序
1. 前端开启摄像头 `navigator.mediaDevices.getUserMedia()`
2. 前端调用 Java 创建会话 `POST /detection/session`
3. 前端循环截图（640px 宽 JPEG Base64）并调用 Python：
   - `POST {pythonBaseUrl}/analyze/frame?model_name=...&detect_mode=...`
4. 前端更新：
   - 指标卡片（距离、Lux、姿态状态）
   - ECharts 时序曲线（Lux / Distance / Pose）
5. 前端异常事件触发：连续违规 ≥ 3 帧且冷却时间满足 → `POST /detection/event/create`
6. 前端时序数据缓冲并批量上报：`POST /detection/telemetry/report`
7. 停止监测：
   - 前端 MediaRecorder 停止录制并上传回放视频：`POST /detection/session/upload/{sessionId}`
   - 前端结束会话并提交统计：`POST /detection/session/end/{sessionId}`
   - 后端生成会话建议 suggestion 返回

### 3.2 文件分析（Upload）时序
1. 前端上传媒体至 Java：`POST /common/upload` → 返回 `originalUrl`
2. 前端创建分析任务：`POST /detection/task`
3. 前端提交任务：`POST /detection/task/submit`
4. Java 后端拉取 `originalUrl` 并调用 Python 文件分析：
   - `POST /analyze/file?model_name=...&detect_mode=...`
5. Python 输出处理文件路径（processed_path/cover_path）+ summary
6. Java 上传 processed/cover 至 OSS，回写任务状态与诊断建议
7. 前端轮询任务：`GET /detection/task/{taskId}`，展示结果与报告

---

## 4. 前端设计 (Frontend Design)

### 4.1 页面结构
页面：`front/src/views/detection/event/index.vue`

- **顶部控制区**
  - 检测模式：ALL / DISTANCE / POSTURE
  - 模型选择：从后端模型配置加载 + 调用 Python switch
  - 视图模式：实时监测 / 文件分析

- **左侧主区域**
  - 实时视频区：video + overlay canvas +（可选）标注帧 img
  - 指标曲线区：ECharts
  - 历史记录：会话/任务列表 + 预览/删除

- **右侧侧栏**
  - 实时指标卡片：距离/Lux/姿态
  - AI 会话建议（live）或 诊断报告（upload）

### 4.2 前端异常事件触发逻辑
- 违规判定：
  - 视距过近：`distance_valid != false && distance_cm > 0 && distance_cm < 30`
  - 坐姿异常：`posture.is_bad_posture == true`
- 抑制策略：
  - 连续帧阈值：`violationThreshold = 3`
  - 冷却时间：`eventCooldown = 10000ms`

此处属于**前端轻量规则引擎**，用于降低后端压力与提升实时性。

### 4.3 回放与导出
- 回放：通过 OSS 签名 URL 获取 `replayVideoUrl` 并播放
- 指标回放：拉取 telemetry 点集，按 offsetMs 与 video.currentTime 联动
- 导出：
  - Excel：`xlsx` 直接导出 telemetry 表
  - PDF：`jspdf` 导出 ECharts 图片

---

## 5. 后端设计 (Backend Design)

### 5.1 会话管理
Controller：`BizMonitorSessionController`
- `POST /detection/session`：开始会话
- `POST /detection/session/end/{sessionId}`：结束会话并生成建议
- `POST /detection/session/upload/{sessionId}`：上传回放视频并写回 OSS URL

Service：`BizMonitorSessionServiceImpl`
- 生成建议：
  - 优先调用 LangChain4j / LLM 生成文本建议
  - 失败则使用规则兜底 `buildSessionSuggestion()`

### 5.2 OSS 文件管理
- 回放视频存储路径：`detection/replay/{datePath}/{sessionId}_{uuid}.{ext}`
- 通过 `AliOssUtil.upload(byte[], objectName)` 上传

### 5.3 权限与数据隔离
- 列表查询时非管理员只能查看自己的 session：`bizMonitorSession.setUserId(SecurityUtils.getUserId())`
- 上传回放时校验会话归属，防止越权写入

---

## 6. 算法服务设计 (Algorithm Service Design)

### 6.1 API 设计
服务入口：`python_alg/main.py`

- `GET /health`：健康检查与负载统计
- `GET /models`：模型列表（本地 models 目录）
- `POST /model/switch?model_name=...`：切换模型（支持虚拟模型 OPENCV_LIGHT_FAST）
- `POST /analyze/frame?model_name=...&detect_mode=...`：实时帧分析
- `POST /analyze/file?model_name=...&detect_mode=...`：文件分析

### 6.2 实时背压与丢帧策略
- `MAX_CONCURRENT_FRAMES=1`, `MAX_QUEUE_SIZE=1`
- 超出容量返回：`{"status":"dropped","reason":"busy"}`

该策略保证系统在高负载下维持低延迟，属于**实时推理系统常见的 Backpressure 模式**。

### 6.3 指标计算与算法说明
实现：`python_alg/service/inference.py`

#### 6.3.1 光照/频闪（OpenCV 轻量路径）
- Lux：灰度均值线性映射到 0-1200 lux
- 均匀度：灰度标准差
- 色温：B/R 通道比值启发式估计
- 频闪指数（svm_index）：
  - DC：EMA 低通
  - AC：亮度 - DC
  - 取 AC RMS / DC，再做缩放与截断

#### 6.3.2 视距估计（基于检测框宽度）
- 使用针孔近似：`distance = REAL_FACE_WIDTH_CM * FOCAL_LENGTH / box_width`
- 告警阈值：30cm

#### 6.3.3 坐姿分析（Pose Keypoints）
- 头倾角：双眼连线角度
- 肩部倾斜：双肩连线角度
- 颈部角度：鼻尖到肩中点角度（近似）
- 坐姿异常阈值：head_tilt > 15 或 shoulder_tilt > 10

#### 6.3.4 质量门控（距离有效性）
当姿态极端时，距离估计易失真：
- head_tilt > 25 或 shoulder_tilt > 20
- distance_valid=false，distance_cm=0，并关闭 close_distance 告警

---

## 7. 数据模型与接口契约 (Data Model & Contract)

> 说明：以下为设计级字段定义，最终以数据库表结构与 Domain 类为准。

### 7.1 Monitor Session（会话）
- sessionId
- userId
- startTime/endTime
- avgLux
- avgDistance
- badPostureCount
- totalDuration/focusDuration
- replayVideoUrl
- suggestion

### 7.2 Telemetry（时序指标点）
- sessionId
- offsetMs
- sampleTime
- lux
- distanceCm
- poseScore
- slumpAngle
- shoulderBalance

### 7.3 Event（异常事件）
- sessionId
- eventType：CLOSE_DISTANCE / BAD_POSTURE / LIGHT_LOW / LIGHT_HIGH / FLICKER_HIGH（扩展）
- eventValue
- eventMsg
- snapshotUrl 或 snapshotBase64（入库策略需明确）

### 7.4 Analysis Task（文件分析任务）
- taskId
- originalUrl
- processedUrl
- coverUrl
- status：0待提交/1处理中/2成功/3失败
- riskLevel
- diagnosisResult

---

## 8. 异常处理与降级 (Resilience)
1. **算法服务不可用**：前端提示网络/服务异常，自动加大推理间隔。
2. **算法负载过高**：Python 返回 dropped，前端自适应降低 FPS（延长 delayMs）。
3. **LLM 建议不可用**：后端规则建议兜底，不影响会话结束落库。
4. **OSS 访问控制**：前端通过 `/common/oss/getPresignedUrl` 获取签名 URL，避免裸链泄漏。

---

## 9. 性能指标与容量规划 (Performance)
- 实时帧推理：建议单实例保持 5-10FPS（依模型而定）。
- Telemetry 上报：批量上报（200ms 或 5点触发）降低后端写入压力。
- 文件分析：视频逐帧处理，建议引入采样率/关键帧策略以控制耗时（可作为后续优化项）。

---

## 10. 安全与合规 (Security & Compliance)
- 鉴权：Java 侧接口均由 RuoYi 权限体系控制（`@PreAuthorize`）。
- 隐私：默认不落地原始视频，回放录制需用户主动开启实时监测。
- 数据隔离：非管理员仅可访问本人会话/任务。


