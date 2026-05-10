# 瞳心守护 - AI智能助手“瞳瞳” PRD (产品需求文档)

## 1. 文档概览
| 版本 | 日期 | 作者 | 状态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| v1.0 | 2026-02-23 | Cascade | 草稿 | 初始版本 |
| v1.1 | 2026-02-23 | Cascade | 草稿 | 补充范围边界、权限矩阵、验收用例、埋点日志、风险与里程碑、NFR 指标 |

## 2. 项目背景
《瞳心守护》App 积累了大量的用户视力健康数据（照度、坐姿、行为日志等）。为了帮助用户更好地理解这些专业指标，并提供即时的护眼咨询服务，需要引入一个具备领域知识库支撑的智能 AI 助手。

## 3. 产品目标
1. **专业咨询**：提供基于科学近视防控知识库的精准问答。
2. **数据解读**：支持用户上传监测数据文件（Excel/PDF/TXT），进行深度解析与风险评估。
3. **情感陪护**：以专业、耐心、温暖的形象（瞳瞳）与用户交流，提升护眼依从性。
4. **个性化方案**：结合用户历史档案与实时咨询，动态推荐护眼整改建议。

## 4. 功能需求

### 4.1 核心功能模块
1. **多会话管理 (Multi-Session)**：
   - 支持创建、切换、删除多个对话会话。
   - 自动根据首条消息生成会话标题。

2. **流式智能对话 (Streaming Chat)**：
   - 采用 SSE (Server-Sent Events) 技术实现流式响应，提升交互流畅感。
   - 对接大语言模型（如通义千问等），集成 RAG（检索增强生成）技术。

3. **多格式文件上传与解析 (File Analysis)**：
   - 支持上传 `.txt`, `.pdf`, `.xls`, `.xlsx` 格式文件。
   - 文件内容解析后注入“会话私有知识库”，仅在当前会话内可引用。

4. **领域知识库 (RAG Knowledge Base)**：
   - 内置“科学近视防控指南”、“家庭光环境健康标准”、“坐姿矫正”、“护眼饮食”、“App使用手册”等权威资料。
   - AI 回答优先检索知识库，降低幻觉与错误建议风险。

5. **消息渲染与体验**：
   - 支持 Markdown 渲染（加粗、列表、代码块等）。
   - 支持欢迎引导建议（快捷问题 Chips）。

### 4.2 角色定义（AI 人设）
- **名称**：瞳瞳
- **定位**：温柔、专业、耐心的视觉健康顾问。
- **语言风格**：手机端友好、分段清晰、避免生硬 AI 话术。
- **内容边界**：仅回答视觉健康、眼科常识、App 功能使用相关问题；对无关话题礼貌拒绝。

## 5. 业务规则与约束
1. **会话隔离**：会话 A 上传的资料不得在会话 B 引用。
2. **安全与合规**：提示“仅供参考，不作为医疗诊断依据”。
3. **文件限制**：支持格式 txt/pdf/xls/xlsx；建议限制大小（如 10~20MB）并进行异常提示。
4. **回答长度**：单次回复建议控制在 150 字左右（由 system prompt 约束）。

## 6. 验收标准
- **流式输出**：对话请求后 2 秒内首 token 输出，且连续输出直至完成。
- **文件解析**：上传 Excel/TXT 后，AI 能引用其中内容给出结构化解读与风险提示。
- **会话隔离**：清除会话资料后，本会话不再引用先前上传内容。
- **知识库覆盖**：询问 20-20-20 法则、读写照度标准等问题时，输出与知识库一致。
- **权限控制**：未登录或无权限时，不可创建会话、上传资料或发起对话。

---

## 7. 需求范围与边界 (Scope)

### 7.1 In Scope（本期范围）
| 模块 | 功能点 | 说明 |
| :--- | :--- | :--- |
| 会话管理 | 多会话 CRUD | 支持创建、切换、删除会话及清空记录 |
| 对话交互 | 流式 SSE 对话 | 实现首字秒开的流畅对话体验 |
| RAG 检索 | 静态知识库检索 | 覆盖近视防控、光环境标准等专业语料 |
| 会话资料 | 多格式文件上传 | 支持 txt/pdf/xls/xlsx 解析注入 |
| 会话资料 | 资料清理 | 支持手动清除本会话关联的上传资料 |
| 内容展示 | Markdown 渲染 | 支持表格、列表、加粗等专业排版 |

### 7.2 Out of Scope（本期不做）
| 项目 | 说明 |
| :--- | :--- |
| 图片/多媒体分析 | 本期 AI 仅处理文本与文档，不支持图片/视频直接分析 |
| 跨会话资料共享 | 资料仅限当前 session 隔离使用 |
| 语音交互 | 本期仅支持文本输入与展示 |

## 8. 角色与权限矩阵 (RBAC)
| 角色 | 会话管理 | 流式对话 | 文件分析 | 清理记录/资料 | 导出记录 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 普通用户 | ✓（本人） | ✓ | ✓（本人） | ✓（本人） | ✓（本人） |
| 管理员 | ✓（全量） | ✓ | ✓（全量） | ✓（全量） | ✓ |

## 9. 验收用例 (Acceptance Test Cases)
| 编号 | 场景 | 操作步骤 | 期望结果 |
| :--- | :--- | :--- | :--- |
| AC-AI-01 | 新建会话 | 点击“新对话” | 列表出现新会话，sessionId 更新，聊天区清空 |
| AC-AI-02 | 流式对话 | 发送“你好” | 瞳瞳头像出现，文字流式逐个吐出，无卡顿 |
| AC-AI-03 | 知识库检索 | 询问“什么是20-20-20法则” | AI 准确说出知识库中关于该法则的定义 |
| AC-AI-04 | Excel 文件分析 | 上传包含照度数据的 Excel | AI 解析成功并能总结出数据中的环境光风险 |
| AC-AI-05 | 会话隔离测试 | 在 A 会话上传资料并提问 | 切到 B 会话提问相同问题，AI 应表示不知道该资料 |
| AC-AI-06 | 资料清理 | 点击“清除资料”后提问 | AI 不再能引用之前上传的文件内容 |
| AC-AI-07 | Markdown 渲染 | 发送含列表或代码的指令 | 界面排版美观，无原始标签外露 |

## 10. 埋点与日志建议
- **埋点**：`ai_chat_send` (用户提问), `ai_file_ingest` (文件导入成功), `ai_session_delete` (会话删除)。
- **日志**：LLM 响应首 token 时延、RAG 检索分值(score)、文件解析耗时。

## 11. 非功能性指标 (NFR)
| 指标 | 目标值 | 验收方式 |
| :--- | :--- | :--- |
| 响应时延 | 首字输出 < 2s | 前端计时 |
| 文件解析上限 | 200 字符 (当前截断策略) | 后端 Redis 校验 |
| 并发支持 | 支持 50+ 活跃 SSE 连接 | 压测工具 |
| 存储有效期 | 资料存储 7 天 | Redis TTL 验证 |

## 12. 风险与对策
- **风险**：LLM 幻觉导致错误医学建议；**对策**：System Prompt 强制引用知识库 + 免责声明。
- **里程碑**：M1-基础对话；M2-静态 RAG；M3-文件解析；M4-UI 优化与合规上线。



# 瞳心守护 - AI智能助手“瞳瞳” SDD (软件设计文档)

## 1. 文档信息
| 版本 | 日期 | 作者 | 状态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| v1.0 | 2026-02-23 | Cascade | 草稿 | 初始版本（含 RAG 架构与流式设计） |
| v1.1 | 2026-02-23 | Cascade | 草稿 | 插入文件解析规格、Redis 存储设计、RAG 参数与降级策略表 |
| v1.2 | 2026-02-23 | Cascade | 草稿 | 修正章节编号，补充历史记录分页接口契约与返回示例 |

## 2. 总体架构设计 (Architecture)

### 2.1 技术栈选型
系统采用“大模型集成框架 + 向量数据库 + 缓存记忆 + 流式网关”的混合架构：
- **后端框架**：Spring Boot + LangChain4j (0.36.2)
- **大语言模型（Streaming Chat Model）**：OpenAI-compatible（示例：qwen-plus）
- **嵌入模型（Embedding Model）**：text-embedding-v3（1536 维）
- **向量存储（Vector Store）**：RedisEmbeddingStore
- **对话记忆（Chat Memory）**：MessageWindowChatMemory + Redis ChatMemoryStore
- **流式协议**：SSE（`text/event-stream`）

### 2.2 关键组件与职责
- **System Prompt**：`back/ruoyi-admin/src/main/resources/system.txt`，定义人设/边界/回复长度与健康领域约束。
- **知识库语料（静态）**：`back/ruoyi-admin/src/main/resources/content/*.txt`，用于 RAG 检索增强。
- **AI 服务接口**：`com.ruoyi.ai.aiservice.TongTongAiService`（LangChain4j 声明式服务，流式输出）。
- **配置与装配**：`com.ruoyi.ai.config.AiConfig`（Embedding、Retriever、ChatMemory、StreamingChatModel、AiServices Builder、知识库初始化）。
- **对话与会话控制器**：`com.ruoyi.ai.controller.BizAiChatRecordController`（多会话、SSE chat、上传文件、清理知识、删除会话、落库记录）。
- **会话知识服务**：`com.ruoyi.ai.service.impl.SessionKnowledgeServiceImpl`（会话私有资料的导入、获取、清理）。
- **记忆存储**：`com.ruoyi.ai.repository.RedisChatMemoryStore`（对话上下文落 Redis，供 LangChain4j Memory 使用）。

---

## 3. 后端核心逻辑深度解析（重点）

### 3.1 Prompt 工程（SystemMessage fromResource）
- `TongTongAiService.chat()` 使用 `@SystemMessage(fromResource = "system.txt")`。
- System Prompt 明确约束：
  - 领域边界（仅视觉健康/护眼/APP功能）
  - 语气风格（温柔、耐心、手机端分段）
  - 输出长度（约 150 字）
  - 当用户上传数据时需要结合国标阈值做风险识别与整改建议

### 3.2 静态知识库（RAG）初始化
代码：`AiConfig.initKnowledgeBase()`
1. 启动时扫描 `resources/content` 目录。
2. `FileSystemDocumentLoader.loadDocuments(..., new TextDocumentParser())` 加载 TXT。
3. `EmbeddingStoreIngestor`：完成向量化并存入 Redis。

#### 3.2.1 RAG 入库与检索参数表
| 参数名称 | 配置值 | 说明 |
| :--- | :--- | :--- |
| **Splitter** | Recursive (500, 50) | 递归切分，块大小 500 字符，重叠 50 字符 |
| **Dimension** | 1536 | 匹配 text-embedding-v3 向量维度 |
| **Min Score** | 0.6 | 相似度阈值，低于此分值的片段将被舍弃 |
| **Max Results** | 3 | 单次对话召回的最相关片段数量 |

该流程实现了典型的 **RAG（Retrieval-Augmented Generation）**：
- 文档分块 → 向量化 → 入库 → 相似度检索 → 作为上下文注入 LLM。

#### 3.2.2 知识库加载与部署注意事项
1. **路径配置化建议**：当前 `AiConfig.java` 中知识库路径使用硬编码（绝对路径）。生产环境应通过 `@Value("${ai.knowledge-path}")` 注入，或采用类路径扫描（`new ClassPathResource("content")`）。
2. **向量维度匹配**：Redis 向量库维度必须与 Embedding 模型（如 `text-embedding-v3` 的 1536 维）严格一致，否则会导致初始化或检索异常。
3. **RAG 调参策略**：
   - **minScore (0.6)**：控制回答相关度。若发现 AI 回答经常出现“我不知道”，可适当降低（如 0.5）；若发现 AI 经常胡编乱造，应提高。
   - **maxResults (3)**：控制上下文长度。增加此值可提供更多信息，但会增加 Token 消耗及首字延迟。

### 3.3 会话私有资料（动态上下文）注入机制
控制器：`BizAiChatRecordController`

#### 3.3.1 文件解析规格 (Parsing Specification)
系统通过 `FileDocumentParser` 与 `SessionKnowledgeServiceImpl` 实现多格式支持：

| 文件类型 | 解析组件 | 逻辑说明 |
| :--- | :--- | :--- |
| **TXT** | BufferedReader | UTF-8 编码读取，按行拼接 |
| **PDF** | PDFBox | 抽取文本层，当前不支持扫描件 OCR |
| **Excel** | Apache POI | 逐 Sheet/Row/Cell 扫描，Row 内 Cell 用 ` | ` 分隔，保留表格语义 |

#### 3.3.2 注入与截断策略
- **接口**：`POST /ai/ai/file/uploadTxt`
- **流程**：解析文件 → 取前 **200 字符** (截断) → 存入 Redis。
- **目的**：将用户上传的报表片段直接喂给大模型，实现“即读即聊”。

#### 3.3.3 性能限制与超时处理（工程建议）
为保障服务稳定性，建议在“上传资料解析”链路上实施以下工程约束（部分为建议项，可与网关/配置联动）：

| 约束项 | 建议值 | 处理逻辑 |
| :--- | :--- | :--- |
| 单文件大小上限 | 10MB（建议） | 前端 `before-upload` 拦截；后端按 `MultipartFile.getSize()` 校验并拒绝 |
| 解析耗时目标 | < 5s（建议） | 前端展示“解析中”；后端记录解析耗时指标用于告警 |
| 后端请求超时 | 30s（建议） | 由网关/容器超时控制；超时返回错误并提示用户重试 |
| Redis 存储策略 | 覆盖写（已实现） | 同 sessionId 仅保留最新资料，新上传覆盖旧内容 |
| 字符保留上限 | 200（已实现） | 确保 prompt 增强不致 token 膨胀，避免影响首 token 时延 |

#### 3.3.4 对话时增强 (Augmentation)
- 接口：`GET /ai/ai/chat`
- 逻辑：读取会话资料全文，若存在则在 User Message 前注入 `【背景资料】...`。

### 3.4 对话记忆（Memory）与持久化
- `AiConfig.chatMemoryProvider()`：`MessageWindowChatMemory(maxMessages=20)`
- `chatMemoryStore(redisChatMemoryStore)`：实现跨请求连续对话。

---

## 4. 前端交互设计（与后端对齐）

### 4.1 会话管理
前端页面：`front/src/views/ai/ai/index.vue`
- 左侧：对话窗口（Markdown 渲染 + typing 状态）
- 右侧：会话列表（新建/切换/删除）
- sessionId 持久化：localStorage `ai_session_id`

### 4.2 文件上传与清理
- 上传：`/ai/ai/file/uploadTxt`（fetch + FormData + Bearer Token）
- 清理资料：`POST /ai/ai/file/clear?sessionId=...`

---

## 5. 数据模型（设计级字段字典）

### 5.1 会话（BizAiChatSession）
来源：`com.ruoyi.ai.domain.BizAiChatSession`

| 字段 | 类型 | 含义 | 说明 |
| :--- | :--- | :--- | :--- |
| id | Long | 主键ID | 记录行标识 |
| userId | Long | 用户ID | 归属用户，隔离依据 |
| sessionId | String | 会话业务标识 | 格式如 `session_1700000000000` |
| title | String | 会话标题 | 首条消息截断生成 (<=30字) |
| lastMessageTime | Date | 最后对话时间 | 列表排序依据 |

### 5.2 聊天记录（BizAiChatRecord）
来源：`com.ruoyi.ai.domain.BizAiChatRecord`

| 字段 | 类型 | 含义 | 说明 |
| :--- | :--- | :--- | :--- |
| id | Long | 主键ID | 记录行标识 |
| role | String | 角色 | user/assistant/system |
| content | String | 消息内容 | 支持 Markdown |
| errorFlag | String | 是否报错 | 0正常/1失败 |

### 5.3 Redis 存储设计 (Key Design)
| Key 模板 | 类型 | 有效期 | 说明 |
| :--- | :--- | :--- | :--- |
| `ai:session:doc:{sessionId}` | String | 7 天 | 会话私有资料文本 (全文模式) |
| `messages:{sessionId}` | List | - | LangChain4j ChatMemory 历史记录 |
| `embedding-store` | Hash | 永久 | 静态知识库向量索引 (由 RedisEmbeddingStore 维护) |

---

## 6. 接口契约（对齐代码）

### 6.1 会话接口
| 接口 | 方法 | 入参 | 返回示例 (AjaxResult) | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| `/ai/ai/session/create` | POST | `{title?}` | `{"code":200, "data":{"sessionId":"..."}}` | 创建会话 |
| `/ai/ai/session/list` | GET | - | `{"code":200, "data":[...]}` | 当前用户会话列表 |
| `/ai/ai/session/{sessionId}` | DELETE | - | `{"code":200, "msg":"操作成功"}` | 删除会话及关联数据 |

### 6.2 历史记录分页查询
- **路径**：`GET /ai/ai/list`
- **参数**：`pageNum`, `pageSize`, `sessionId?`, `role?`
- **返回示例 (TableDataInfo)**：
  ```json
  {
    "total": 42,
    "rows": [
      {
        "id": 1,
        "role": "user",
        "content": "你好",
        "createTime": "2026-02-23 10:00:00"
      },
      {
        "id": 2,
        "role": "assistant",
        "content": "你好，我是瞳瞳...",
        "createTime": "2026-02-23 10:00:02"
      }
    ],
    "code": 200,
    "msg": "查询成功"
  }
  ```

### 6.3 对话接口（SSE）
- **路径**：`GET /ai/ai/chat`
- **参数**：`sessionId`, `message`
- **返回流格式**：
  ```text
  data: 你
  data: 好
  data: ，
  data: 我是
  data: 瞳瞳
  ```
- **后端行为**：逐 token 推送；结束后异步将 Full Response 落库 `biz_ai_chat_record`。

### 6.4 文件分析接口
- **路径**：`POST /ai/ai/file/uploadTxt`
- **入参**：`file: MultipartFile`, `sessionId: String`
- **返回示例**：`{"code":200, "msg":"文件解析成功，共导入 156 字符"}`

---

## 7. 安全、合规与降级

### 7.1 鉴权与隔离
- 所有操作均通过校验 `userId` 与 `sessionId` 归属关系防止越权。

### 7.2 异常码与降级策略表
| 异常场景 | 表现 | 降级处理 |
| :--- | :--- | :--- |
| **LLM 服务超时** | SSE 连接中断 | 前端捕获并提示“[回答已中断]”，不计入离线对话记忆 |
| **Redis 向量库离线** | RAG 检索异常 | 降级为纯 LLM 对话，忽略知识库增强 |
| **文件解析异常** | 上传接口返回 500 | 弹出错误提示，引导用户检查文件加密状态或格式 |
| **敏感词命中** | LLM 拒答或返回通用文案 | 引导用户咨询眼科健康相关话题 |

### 7.3 业务异常分类与交互建议
针对 AI 业务全链路，细化异常处理如下：

| 异常类别 | 具体原因 | 后端响应码/行为 | 前端展示/交互建议 |
| :--- | :--- | :--- | :--- |
| **鉴权/权限** | 未登录或 Token 失效 | 401 Unauthorized | 弹窗提示并跳转登录页 |
| **会话安全** | 试图访问/清理他人 sessionId | 500 (非法操作提示) | 报错提示“无权操作该会话”，自动切回有效会话 |
| **文件校验** | 上传非白名单格式（如图片/压缩包） | 500 (不支持的文件类型) | 阻断上传并气泡提示“仅支持txt/pdf/excel” |
| **存储异常** | Redis 离线，无法读写 Memory/会话资料 | Log Error + 降级 | 提示“历史记忆暂时不可用，进入即时对话模式” |
| **模型推理** | LLM 接口限流 (429) 或服务下线 (503) | Flux.error / SSE 中断 | 提示“瞳瞳正在休息，请稍后再试”，提供重试按钮 |
| **内容解析** | PDF 扫描件或加密 Excel 无法读取文本 | 500 (无法导入) | 提示“文件内容解析为空，请确保文件可编辑且含文字层” |

---

## 8. 非功能性要求 (NFR)
- 首 token 延迟：<= 2s
- 存储有效期：会话资料 7 天自动失效
- 记忆窗口：20 条消息
