# 瞳心守护 - 光环境扫描系统 PRD (产品需求文档)

## 1. 文档概览
| 版本 | 日期 | 作者 | 状态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| v1.0 | 2026-02-23 | Cascade | 草稿 | 初始版本 |
| v1.1 | 2026-02-23 | Cascade | 草稿 | 补充角色权限、验收用例、范围边界、风险管理附录 |

## 2. 项目背景
光环境（照度、均匀度、色温、频闪）是影响青少年视力健康的关键环境因素。传统的单一测光表无法提供空间维度的直观反馈。本系统通过“机器视觉+伪彩映射”技术，将抽象的光照数据转化为直观的热力图，并结合 AI 提供专业建议。

## 3. 产品目标
1. **多维指标量化**：实现照度(Lux)、均匀度、色温(K)、频闪(SVM)的同步监测。
2. **空间视觉化**：生成光照伪彩热力图，直观展示桌面或房间的光照分布。
3. **闭环诊断**：提供“原图 vs 热力图”对比，并由 AI 专家给出整改方案。
4. **数据追溯**：支持会话回放、时序热力图分析及多格式导出。

## 4. 功能需求

### 4.1 核心指标标准定义
系统基于 OpenCV 算法引擎，对光环境进行以下维度的专业评估：

| 指标名称 | 专业术语 | 理想范围 | 异常影响 |
| :--- | :--- | :--- | :--- |
| **平均照度** | Average Illuminance (Eav) | 300 - 800 lux | 过低引起视疲劳，过高产生眩光。 |
| **光照均匀度** | Uniformity (U0) | > 0.7 | 均匀度差会导致瞳孔频繁调节，加速疲劳。 |
| **频闪指数** | SVM (Stroboscopic Visual Measure) | < 0.05 | 高频闪会导致头痛、视觉干扰。 |
| **相关色温** | CCT (Correlated Color Temperature) | 3000K - 5000K | 过高(蓝光多)影响睡眠，过低(红黄)易昏睡。 |

### 4.2 关键功能模块
1. **实时扫描工作台**：
   - 动态扫描线 UI，模拟专业扫描仪交互。
   - 实时提取每帧指标并同步至 ECharts 多维趋势图。
2. **伪彩热力图生成**：
   - **单帧快拍分析**：捕获当前画面，生成 256 色阶伪彩映射图，展示亮度梯度。
   - **实时热力图矩阵**：在回放中展示“时间 × 指标强度”的二维热力图。
3. **图像对比系统**：
   - 支持“环境原图”与“分析热力图”左右分屏/遮罩对比，清晰展示阴影区与高亮区。
4. **回放与深度复盘**：
   - 记录扫描视频流，回放时支持点击指标曲线跳转视频对应帧。
5. **智能建议与报告**：
   - 集成 LLM 专家模型，根据扫描数据输出中文整改建议。
   - 支持一键导出 PDF 诊断报告与 Excel 原始数据。

## 5. 验收标准
- 算法执行时延：LIGHT 模式单帧处理 < 10ms。
- 热力图准确性：伪彩梯度应与画面灰度值呈线性/对数正相关。
- 报告完整性：导出的 PDF 应包含指标详情、对比图及专家建议。

## 6. 用户画像与使用场景 (Personas & Scenarios)
### 6.1 典型用户画像
- **学生/家长**：关注“是否偏暗/是否频闪/是否需要补光”，希望得到简单明确的整改建议。
- **学校/机构管理人员**：关注多房间/多教室的光环境达标情况，希望通过图片上传形成可存档报告。
- **企业用户（办公）**：关注显示器/工位照明舒适度与长时工作健康风险。

### 6.2 使用场景
- **S1 实时扫描**：开灯/关灯/调整台灯角度时，实时观察照度与均匀度趋势变化。
- **S2 单帧深度扫描**：固定机位快拍桌面，生成热力图用于定位暗区与眩光区。
- **S3 文件上传扫描**：上传手机拍摄的环境图片，生成结论与报告，用于整改验收。
- **S4 回放复盘**：回看一段学习过程的光照波动与频闪风险（曲线/热力图）。

## 7. 需求范围与边界 (Scope)

### 7.1 In Scope（本期范围）
| 模块 | 功能点 | 说明 |
| :--- | :--- | :--- |
| 实时扫描 | 摄像头实时采样（LIGHT） | 2s 周期采样，多指标曲线展示 |
| 实时扫描 | 实时趋势曲线 | 照度/均匀度/色温/SVM（UI展示） |
| 深度分析 | 单帧快拍分析 | 可保存记录；产品口径包含“生成热力图”（实现以服务能力为准） |
| 文件分析 | 上传图片深度扫描 | 生成热力图、结论、建议并落库 |
| 图像对比 | 原图 vs 热力图对比 | 左右分屏预览；支持放大预览 |
| 历史记录 | 扫描历史列表 | 分页、详情、删除 |
| 回放复盘 | 视频回放 + 指标联动 | 支持点击曲线跳转视频时刻 |
| 导出 | Excel/PDF 导出 | 记录导出 + 指标点集导出 |
| AI建议 | 专家建议 | LLM 优先，规则兜底 |

### 7.2 Out of Scope（本期不做）
| 项目 | 说明 |
| :--- | :--- |
| 绝对照度标定 | 当前 Lux 为工程映射值；若需精密测光需相机标定与传感器模型 |
| 视频文件离线扫描 | 当前 upload 以图片为主；视频离线扫描属于后续迭代 |
| 多房间批量报表 | 多地点批量汇总与趋势统计属于运营/管理侧能力 |

## 8. 角色与权限矩阵 (RBAC)
| 角色 | 实时扫描 | 上传扫描 | 查看历史 | 删除记录 | 导出 | 查看他人数据 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 普通用户 | ✓ | ✓ | ✓（仅本人） | ✓（仅本人） | ✓（仅本人） | ✗ |
| 管理员 | ✓ | ✓ | ✓（全量） | ✓（全量） | ✓（全量） | ✓ |

> 权限控制由 RuoYi `@PreAuthorize` + 数据归属（userId）共同实现；私有 OSS 资源通过签名 URL 下发。

## 9. 交互与展示规范 (UX)
### 9.1 指标展示
- **照度 Lux**：低于 300 高亮告警（红）；高于 750/800 预警（黄）；区间内绿色。
- **均匀度**：建议展示 0..1 归一化值（当前实现为标准差，需在 UI 解释口径）。
- **频闪 SVM**：默认提示“工程估计值”；高于阈值时给出“可能存在频闪风险”。
- **色温**：以区间提示（暖/中性/冷）。

### 9.2 图像对比清晰度要求
- 原图与热力图应保持同尺寸、同裁剪区域，避免对比错位。
- 支持点击放大预览，便于观察阴影区、反光区、眩光区。

## 10. 验收用例 (Acceptance Test Cases)
| 编号 | 场景 | 操作步骤 | 期望结果 |
| :--- | :--- | :--- | :--- |
| AC-01 | 实时扫描启动 | 点击“开启摄像头” | 视频画面显示；曲线开始刷新；指标卡有数值 |
| AC-02 | 光照偏暗判定 | 关闭主灯或遮挡镜头 | avgLux 明显下降；evalResult 变为偏暗/不达标；提示整改建议 |
| AC-03 | 单帧深度分析 | 点击“单帧分析（生成热力图）” | 生成并保存一条记录；结果预览出现原图与热力图 |
| AC-04 | 上传图片分析 | 上传 JPG/PNG | 返回 avgLux/uniformity/svmIndex/colorTemp；生成热力图与建议；历史新增记录 |
| AC-05 | 回放联动 | 打开含 sessionId 的详情 | 视频可播放；曲线可显示；点击曲线点视频跳转对应时刻 |
| AC-06 | 指标 Excel 导出 | 详情中导出指标 Excel | 下载成功；包含 offsetMs、avgLux、uniformity、svmIndex、colorTemp |
| AC-07 | PDF 报告导出 | 详情中导出 PDF | 下载成功；包含指标、结论、建议、图像对比 |
| AC-08 | 权限隔离 | 普通用户登录 | 仅能查看/删除/导出本人记录；无法访问他人记录 |

## 11. 埋点与日志（可观测性）
### 11.1 前端埋点建议
| 事件 | 触发时机 | 字段 |
| :--- | :--- | :--- |
| envscan_live_start | 开启实时扫描 | userId, time |
| envscan_live_stop | 停止实时扫描 | sessionId, duration |
| envscan_frame_analyze | 单帧深度分析 | success, latency |
| envscan_file_analyze | 上传深度分析 | fileSize, success, latency |
| envscan_export_pdf | 导出 PDF | scanId |
| envscan_export_excel | 导出 Excel | scanId/sessionId |

### 11.2 后端日志建议
- Java：记录 Python 调用耗时、OSS 上传耗时、LLM 生成耗时/降级原因。
- Python：输出 execution_ms、dropped_ratio（若启用）与异常栈。

## 12. 风险与对策 (Risks & Mitigations)
| 风险 | 影响 | 对策 |
| :--- | :--- | :--- |
| Lux 为工程映射值非绝对照度 | 可能与真实 lux 偏差 | 文档/界面注明“相对照度”；后续做标定曲线 |
| 频闪 SVM 为帧率级估计 | 无法替代专业频闪仪 | 定义为“风险提示指标”；必要时接入硬件传感器 |
| 单帧热力图链路不一致 | 产品期望与实现偏差 | 统一 Python 输出 heatmap；或 Java 落地临时文件复用 analyze/file |
| OSS 签名过期 | 图片/视频不可预览 | 签名失败重试；前端缓存短时签名并自动刷新 |

## 13. 里程碑计划 (Milestones)
| 阶段 | 工作项 | 输出物 |
| :--- | :--- | :--- |
| M1 | 实时扫描 + 曲线 | 可用页面、指标曲线、基础阈值提示 |
| M2 | 文件深度扫描 + 热力图 | analyze/file 全链路、原图/热力图对比 |
| M3 | 回放复盘 + 导出 | 详情回放联动、Excel/PDF 导出 |
| M4 | AI 建议与降级 | LLM 接入、规则兜底、性能优化 |


## 6. 用户画像与使用场景 (Personas & Scenarios)
### 6.1 典型用户画像
- **学生/家长**：关注“是否偏暗/是否频闪/是否需要补光”，希望得到简单明确的整改建议。
- **学校/机构管理人员**：关注多房间/多教室的光环境达标情况，希望通过图片上传形成可存档报告。
- **企业用户（办公）**：关注显示器/工位照明舒适度与长时工作健康风险。

### 6.2 使用场景
- **S1 实时扫描**：开灯/关灯/调整台灯角度时，实时观察照度与均匀度趋势变化。
- **S2 单帧深度扫描**：固定机位快拍桌面，生成热力图用于定位暗区与眩光区。
- **S3 文件上传扫描**：上传手机拍摄的环境图片，生成结论与报告，用于整改验收。
- **S4 回放复盘**：回看一段学习过程的光照波动与频闪风险（曲线/热力图）。

## 7. 需求范围与边界 (Scope)

### 7.1 In Scope（本期范围）
| 模块 | 功能点 | 说明 |
| :--- | :--- | :--- |
| 实时扫描 | 摄像头实时采样（LIGHT） | 2s 周期采样，多指标曲线展示 |
| 实时扫描 | 实时趋势曲线 | 照度/均匀度/色温/SVM（UI展示） |
| 深度分析 | 单帧快拍分析 | 可保存记录；产品口径包含“生成热力图”（实现以服务能力为准） |
| 文件分析 | 上传图片深度扫描 | 生成热力图、结论、建议并落库 |
| 图像对比 | 原图 vs 热力图对比 | 左右分屏预览；支持放大预览 |
| 历史记录 | 扫描历史列表 | 分页、详情、删除 |
| 回放复盘 | 视频回放 + 指标联动 | 支持点击曲线跳转视频时刻 |
| 导出 | Excel/PDF 导出 | 记录导出 + 指标点集导出 |
| AI建议 | 专家建议 | LLM 优先，规则兜底 |

### 7.2 Out of Scope（本期不做）
| 项目 | 说明 |
| :--- | :--- |
| 绝对照度标定 | 当前 Lux 为工程映射值；若需精密测光需相机标定与传感器模型 |
| 视频文件离线扫描 | 当前 upload 以图片为主；视频离线扫描属于后续迭代 |
| 多房间批量报表 | 多地点批量汇总与趋势统计属于运营/管理侧能力 |

## 8. 角色与权限矩阵 (RBAC)
| 角色 | 实时扫描 | 上传扫描 | 查看历史 | 删除记录 | 导出 | 查看他人数据 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 普通用户 | ✓ | ✓ | ✓（仅本人） | ✓（仅本人） | ✓（仅本人） | ✗ |
| 管理员 | ✓ | ✓ | ✓（全量） | ✓（全量） | ✓（全量） | ✓ |

> 权限控制由 RuoYi `@PreAuthorize` + 数据归属（userId）共同实现；私有 OSS 资源通过签名 URL 下发。

## 9. 交互与展示规范 (UX)
### 9.1 指标展示
- **照度 Lux**：低于 300 高亮告警（红）；高于 750/800 预警（黄）；区间内绿色。
- **均匀度**：建议展示 0..1 归一化值（当前实现为标准差，需在 UI 解释口径）。
- **频闪 SVM**：默认提示“工程估计值”；高于阈值时给出“可能存在频闪风险”。
- **色温**：以区间提示（暖/中性/冷）。

### 9.2 图像对比清晰度要求
- 原图与热力图应保持同尺寸、同裁剪区域，避免对比错位。
- 支持点击放大预览，便于观察阴影区、反光区、眩光区。

## 10. 验收用例 (Acceptance Test Cases)
| 编号 | 场景 | 操作步骤 | 期望结果 |
| :--- | :--- | :--- | :--- |
| AC-01 | 实时扫描启动 | 点击“开启摄像头” | 视频画面显示；曲线开始刷新；指标卡有数值 |
| AC-02 | 光照偏暗判定 | 关闭主灯或遮挡镜头 | avgLux 明显下降；evalResult 变为偏暗/不达标；提示整改建议 |
| AC-03 | 单帧深度分析 | 点击“单帧分析（生成热力图）” | 生成并保存一条记录；结果预览出现原图与热力图 |
| AC-04 | 上传图片分析 | 上传 JPG/PNG | 返回 avgLux/uniformity/svmIndex/colorTemp；生成热力图与建议；历史新增记录 |
| AC-05 | 回放联动 | 打开含 sessionId 的详情 | 视频可播放；曲线可显示；点击曲线点视频跳转对应时刻 |
| AC-06 | 指标 Excel 导出 | 详情中导出指标 Excel | 下载成功；包含 offsetMs、avgLux、uniformity、svmIndex、colorTemp |
| AC-07 | PDF 报告导出 | 详情中导出 PDF | 下载成功；包含指标、结论、建议、图像对比 |
| AC-08 | 权限隔离 | 普通用户登录 | 仅能查看/删除/导出本人记录；无法访问他人记录 |

## 11. 埋点与日志（可观测性）
### 11.1 前端埋点建议
| 事件 | 触发时机 | 字段 |
| :--- | :--- | :--- |
| envscan_live_start | 开启实时扫描 | userId, time |
| envscan_live_stop | 停止实时扫描 | sessionId, duration |
| envscan_frame_analyze | 单帧深度分析 | success, latency |
| envscan_file_analyze | 上传深度分析 | fileSize, success, latency |
| envscan_export_pdf | 导出 PDF | scanId |
| envscan_export_excel | 导出 Excel | scanId/sessionId |

### 11.2 后端日志建议
- Java：记录 Python 调用耗时、OSS 上传耗时、LLM 生成耗时/降级原因。
- Python：输出 execution_ms、dropped_ratio（若启用）与异常栈。

## 12. 风险与对策 (Risks & Mitigations)
| 风险 | 影响 | 对策 |
| :--- | :--- | :--- |
| Lux 为工程映射值非绝对照度 | 可能与真实 lux 偏差 | 文档/界面注明“相对照度”；后续做标定曲线 |
| 频闪 SVM 为帧率级估计 | 无法替代专业频闪仪 | 定义为“风险提示指标”；必要时接入硬件传感器 |
| 单帧热力图链路不一致 | 产品期望与实现偏差 | 统一 Python 输出 heatmap；或 Java 落地临时文件复用 analyze/file |
| OSS 签名过期 | 图片/视频不可预览 | 签名失败重试；前端缓存短时签名并自动刷新 |

## 13. 里程碑计划 (Milestones)
| 阶段 | 工作项 | 输出物 |
| :--- | :--- | :--- |
| M1 | 实时扫描 + 曲线 | 可用页面、指标曲线、基础阈值提示 |
| M2 | 文件深度扫描 + 热力图 | analyze/file 全链路、原图/热力图对比 |
| M3 | 回放复盘 + 导出 | 详情回放联动、Excel/PDF 导出 |
| M4 | AI 建议与降级 | LLM 接入、规则兜底、性能优化 |


## 6. 用户画像与使用场景 (Personas & Scenarios)
### 6.1 典型用户画像
- **学生/家长**：关注“是否偏暗/是否频闪/是否需要补光”，希望得到简单明确的整改建议。
- **学校/机构管理人员**：关注多房间/多教室的光环境达标情况，希望通过图片上传形成可存档报告。
- **企业用户（办公）**：关注显示器/工位照明舒适度与长时工作健康风险。

### 6.2 使用场景
- **S1 实时扫描**：开灯/关灯/调整台灯角度时，实时观察照度与均匀度趋势变化。
- **S2 单帧深度扫描**：固定机位快拍桌面，生成热力图用于定位暗区与眩光区。
- **S3 文件上传扫描**：上传手机拍摄的环境图片，生成结论与报告，用于整改验收。
- **S4 回放复盘**：回看一段学习过程的光照波动与频闪风险（曲线/热力图）。

## 7. 需求范围与边界 (Scope)

### 7.1 In Scope（本期范围）
| 模块 | 功能点 | 说明 |
| :--- | :--- | :--- |
| 实时扫描 | 摄像头实时采样（LIGHT） | 2s 周期采样，多指标曲线展示 |
| 实时扫描 | 实时趋势曲线 | 照度/均匀度/色温/SVM（UI展示） |
| 深度分析 | 单帧快拍分析 | 可保存记录；产品口径包含“生成热力图”（实现以服务能力为准） |
| 文件分析 | 上传图片深度扫描 | 生成热力图、结论、建议并落库 |
| 图像对比 | 原图 vs 热力图对比 | 左右分屏预览；支持放大预览 |
| 历史记录 | 扫描历史列表 | 分页、详情、删除 |
| 回放复盘 | 视频回放 + 指标联动 | 支持点击曲线跳转视频时刻 |
| 导出 | Excel/PDF 导出 | 记录导出 + 指标点集导出 |
| AI建议 | 专家建议 | LLM 优先，规则兜底 |

### 7.2 Out of Scope（本期不做）
| 项目 | 说明 |
| :--- | :--- |
| 绝对照度标定 | 当前 Lux 为工程映射值；若需精密测光需相机标定与传感器模型 |
| 视频文件离线扫描 | 当前 upload 以图片为主；视频离线扫描属于后续迭代 |
| 多房间批量报表 | 多地点批量汇总与趋势统计属于运营/管理侧能力 |

## 8. 角色与权限矩阵 (RBAC)
| 角色 | 实时扫描 | 上传扫描 | 查看历史 | 删除记录 | 导出 | 查看他人数据 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 普通用户 | ✓ | ✓ | ✓（仅本人） | ✓（仅本人） | ✓（仅本人） | ✗ |
| 管理员 | ✓ | ✓ | ✓（全量） | ✓（全量） | ✓（全量） | ✓ |

> 权限控制由 RuoYi `@PreAuthorize` + 数据归属（userId）共同实现；私有 OSS 资源通过签名 URL 下发。

## 9. 交互与展示规范 (UX)
### 9.1 指标展示
- **照度 Lux**：低于 300 高亮告警（红）；高于 750/800 预警（黄）；区间内绿色。
- **均匀度**：建议展示 0..1 归一化值（当前实现为标准差，需在 UI 解释口径）。
- **频闪 SVM**：默认提示“工程估计值”；高于阈值时给出“可能存在频闪风险”。
- **色温**：以区间提示（暖/中性/冷）。

### 9.2 图像对比清晰度要求
- 原图与热力图应保持同尺寸、同裁剪区域，避免对比错位。
- 支持点击放大预览，便于观察阴影区、反光区、眩光区。

## 10. 验收用例 (Acceptance Test Cases)
| 编号 | 场景 | 操作步骤 | 期望结果 |
| :--- | :--- | :--- | :--- |
| AC-01 | 实时扫描启动 | 点击“开启摄像头” | 视频画面显示；曲线开始刷新；指标卡有数值 |
| AC-02 | 光照偏暗判定 | 关闭主灯或遮挡镜头 | avgLux 明显下降；evalResult 变为偏暗/不达标；提示整改建议 |
| AC-03 | 单帧深度分析 | 点击“单帧分析（生成热力图）” | 生成并保存一条记录；结果预览出现原图与热力图 |
| AC-04 | 上传图片分析 | 上传 JPG/PNG | 返回 avgLux/uniformity/svmIndex/colorTemp；生成热力图与建议；历史新增记录 |
| AC-05 | 回放联动 | 打开含 sessionId 的详情 | 视频可播放；曲线可显示；点击曲线点视频跳转对应时刻 |
| AC-06 | 指标 Excel 导出 | 详情中导出指标 Excel | 下载成功；包含 offsetMs、avgLux、uniformity、svmIndex、colorTemp |
| AC-07 | PDF 报告导出 | 详情中导出 PDF | 下载成功；包含指标、结论、建议、图像对比 |
| AC-08 | 权限隔离 | 普通用户登录 | 仅能查看/删除/导出本人记录；无法访问他人记录 |

## 11. 埋点与日志（可观测性）
### 11.1 前端埋点建议
| 事件 | 触发时机 | 字段 |
| :--- | :--- | :--- |
| envscan_live_start | 开启实时扫描 | userId, time |
| envscan_live_stop | 停止实时扫描 | sessionId, duration |
| envscan_frame_analyze | 单帧深度分析 | success, latency |
| envscan_file_analyze | 上传深度分析 | fileSize, success, latency |
| envscan_export_pdf | 导出 PDF | scanId |
| envscan_export_excel | 导出 Excel | scanId/sessionId |

### 11.2 后端日志建议
- Java：记录 Python 调用耗时、OSS 上传耗时、LLM 生成耗时/降级原因。
- Python：输出 execution_ms、dropped_ratio（若启用）与异常栈。

## 12. 风险与对策 (Risks & Mitigations)
| 风险 | 影响 | 对策 |
| :--- | :--- | :--- |
| Lux 为工程映射值非绝对照度 | 可能与真实 lux 偏差 | 文档/界面注明“相对照度”；后续做标定曲线 |
| 频闪 SVM 为帧率级估计 | 无法替代专业频闪仪 | 定义为“风险提示指标”；必要时接入硬件传感器 |
| 单帧热力图链路不一致 | 产品期望与实现偏差 | 统一 Python 输出 heatmap；或 Java 落地临时文件复用 analyze/file |
| OSS 签名过期 | 图片/视频不可预览 | 签名失败重试；前端缓存短时签名并自动刷新 |

## 13. 里程碑计划 (Milestones)
| 阶段 | 工作项 | 输出物 |
| :--- | :--- | :--- |
| M1 | 实时扫描 + 曲线 | 可用页面、指标曲线、基础阈值提示 |
| M2 | 文件深度扫描 + 热力图 | analyze/file 全链路、原图/热力图对比 |
| M3 | 回放复盘 + 导出 | 详情回放联动、Excel/PDF 导出 |
| M4 | AI 建议与降级 | LLM 接入、规则兜底、性能优化 |


# 瞳心守护 - 光环境扫描系统 SDD (软件设计文档)

## 1. 文档信息
| 版本 | 日期 | 作者 | 状态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| v1.0 | 2026-02-23 | Cascade | 草稿 | 初始版本 |
| v1.1 | 2026-02-23 | Cascade | 草稿 | 补充接口清单、数据字典、验收与非功能指标附录 |

## 2. 总体架构 (Architecture)

### 2.1 分层与组件
本模块采用“前端可视化工作台 + Java 业务编排与持久化 + Python OpenCV 算法服务”的三层协同架构。

- **前端（RuoYi-Vue / Element Plus / ECharts）**
  - 页面：`front/src/views/detection/scan/index.vue`
  - 职责：摄像头采集、实时趋势曲线、单帧深度分析触发、图像对比预览、回放联动、Excel/PDF 导出

- **Java 后端（Spring Boot / RuoYi Admin）**
  - 控制器：`BizEnvScanController`、`BizEnvScanTelemetryController`
  - 职责：
    1) 扫描记录落库（BizEnvScan）
    2) OSS 私有资源管理（原图/热力图/回放视频）
    3) 环境光时序指标写入与查询（回放曲线/热力图）
    4) AI 专家建议生成（LLM 优先、规则兜底）

- **Python 算法服务（FastAPI / OpenCV）**
  - 入口：`python_alg/main.py`
  - 核心：`python_alg/service/inference.py`
  - 职责：LIGHT 模式光环境指标计算；文件分析生成标注图（processed_path）；提供稳定的低延迟指标输出

### 2.2 核心设计原则
1. **低时延优先（Low-latency First）**：实时扫描采用 LIGHT 模式纯 OpenCV 路径，避免 YOLO 推理开销。
2. **端云协同（Client-Cloud Collaboration）**：实时指标由前端直连 Python 获取；深度分析/落库走 Java 统一编排。
3. **私有对象存储（Private OSS Access Control）**：前端仅通过签名 URL 访问原图/热力图/回放视频。
4. **可解释评估（Explainable Evaluation）**：评估结论 evalResult 由阈值规则生成，AI 建议为增强体验但可降级。

---

## 3. 关键业务流程与时序 (Sequence)

### 3.1 实时扫描（Live）
页面：`front/src/views/detection/scan/index.vue`

1. **启动摄像头**：`getUserMedia({ video:true })`，渲染 video
2. **创建会话**：调用 `POST /detection/session` 获取 sessionId（与回放视频、时序数据绑定）
3. **实时采样**：每 2 秒截图（JPEG Base64），调用 Python：
   - `POST http://127.0.0.1:8000/analyze/frame?detect_mode=LIGHT`
4. **指标映射**：将 Python 输出 light 指标映射为：avgLux / uniformity / svmIndex / colorTemp
5. **趋势曲线**：ECharts 实时绘制 20 个滑动窗口点
6. **时序入库（Telemetry）**：前端缓冲 points，节流批量调用 Java：
   - `POST /detection/envTelemetry/report`
7. **回放录制**：MediaRecorder 将 video 录制为 webm
8. **停止监测**：
   - 上传回放视频：`POST /detection/session/upload/{sessionId}` → OSS
   - 结束会话：`POST /detection/session/end/{sessionId}`
   - 生成扫描记录：`POST /detection/envscan`（addEnvScan）写 BizEnvScan

### 3.2 单帧深度分析（生成热力图并落库）
1. 前端快拍截图 Base64
2. 调用 Java：`POST /detection/envscan/analyze/frame`（analyzeEnvFrame）
3. Java 转发 Python LIGHT 指标计算，并在 saveRecord=true 时：
   - 原图上传 OSS（originalUrl）
   - 写入 BizEnvScan（avgLux/uniformity/svmIndex/colorTemp）
   - 生成 evalResult 与 suggestion
4. 前端获取返回对象，刷新“原图 vs 热力图（若有）”预览与历史列表

> 说明：当前 Java `analyze/frame` 注释指出：Python `/analyze/frame` 默认不返回热力图；若必须“单帧也产热力图”，建议在 Python 侧新增 `heatmap_base64/heatmap_path` 输出或在 Java 侧将单帧落地为临时文件后复用 `/analyze/file` 流程。

### 3.3 文件上传深度扫描（Upload）
1. 前端上传图片至 Java：`/common/upload` → originalUrl
2. 前端调用 Java：`POST /detection/envscan/analyze/file`（analyzeEnvFile）
3. Java 调 Python：`POST {pythonBaseUrl}/analyze/file?detect_mode=LIGHT`，Python 拉取 originalUrl 并处理
4. Python 输出：
   - `processed_path`：处理后图片（当前实现等同“热力/标注图容器”）
   - `summary`：avg_lux/avg_uniformity/avg_color_temp/avg_svm_index
5. Java 读取 processed_path 文件字节并上传 OSS，写入 heatmapUrl
6. Java 生成 evalResult（偏暗/过亮/适宜）与 suggestion，落库 BizEnvScan
7. 前端通过签名 URL 展示“原图 vs 热力图”

---

## 4. 数据模型设计 (Data Model)

### 4.1 扫描记录（BizEnvScan）
用于保存一次光环境分析的结论与证据（原图/热力图）：
- scanId
- userId
- sceneType（如 STUDY）
- scanTime
- avgLux（BigDecimal）
- uniformity（BigDecimal）
- svmIndex（BigDecimal）
- colorTemp（Integer）
- evalResult（String：偏暗/过亮/适宜）
- suggestion（String：AI/规则建议）
- originalUrl（OSS）
- heatmapUrl（OSS）

### 4.2 扫描会话（BizMonitorSession）
复用“异常事件监测”的 session 体系，用于关联回放视频：
- sessionId
- replayVideoUrl
- startTime/endTime

### 4.3 环境光时序（BizEnvScanTelemetry / EnvTelemetry）
用于回放曲线与热力图：
- sessionId
- offsetMs
- sampleTime
- avgLux
- uniformity
- svmIndex
- colorTemp

---

## 5. 接口契约 (API Contract)

### 5.1 前端 API（基于代码调用）
- 扫描记录：
  - `GET /detection/envscan/list`
  - `GET /detection/envscan/{scanId}`
  - `DELETE /detection/envscan/{scanIds}`
  - `POST /detection/envscan` 或 `/detection/envscan/scan`

- 深度分析：
  - `POST /detection/envscan/analyze/file`（输入 originalUrl）
  - `POST /detection/envscan/analyze/frame`（输入 imageBase64，saveRecord）

- 时序数据：
  - `POST /detection/envTelemetry/report`（批量 points）
  - `GET /detection/envTelemetry/list?sessionId=...`

- 回放与签名：
  - `POST /detection/session/upload/{sessionId}`
  - `GET /common/oss/getPresignedUrl?url=...`（前端封装为 `getPresignedUrl`）

### 5.2 Python 算法接口
- `POST /analyze/frame?detect_mode=LIGHT`
  - 输入：image_base64 / imageBase64
  - 输出：light{ lux_value, uniformity_score, color_temp, svm_index }

- `POST /analyze/file?detect_mode=LIGHT`
  - 输入：{ url }
  - 输出：processed_path（处理后图片路径）、summary（avg_* 指标）

---

## 6. 算法设计 (OpenCV Lighting Analytics)

### 6.1 指标计算
实现：`python_alg/service/inference.py::_calculate_advanced_light_metrics`

1. **照度估计（Lux Estimation）**
   - 灰度均值：`avg_brightness = mean(gray)`
   - 线性映射：`lux = (avg_brightness/255)*1200`
   - 工程说明：属于“相对照度”近似；若需绝对照度，需相机-环境标定（增益/曝光/距离）。

2. **均匀度/离散度（Uniformity / Dispersion）**
   - 指标：灰度标准差 `std(gray)`
   - 解释：标准差越小越均匀；可进一步归一化到 U0（min/avg）或 0..1。

3. **相关色温（CCT）**
   - 使用 B/R 通道均值比值估计：`color_temp ≈ 3000 + (B/R)*2500`
   - 属启发式估计，满足“趋势参考”与 UI 反馈。

4. **频闪指数（Pseudo-SVM V2）**
   - DC 分量：EMA 低通 `_BRIGHTNESS_DC`
   - AC 分量：`ac = brightness - DC` 并对 AC 再做低通 `_AC_LP`
   - 指数：`svm = RMS(AC)/DC * SVM_SCALE`，截断至 0..1
   - 工程解释：真实 SVM 需高频采样，本实现适用于普通摄像头帧率下的“频闪风险近似”。

### 6.2 热力图生成（Pseudo-color Heatmap）
从 Java `analyze/file` 的实现可以看到：Python 输出的 `processed_path` 被当作“热力分析图”上传 OSS。

建议在文档中定义热力图生成的标准算法（便于验收与后续扩展）：
1. 将原图转灰度并做亮度归一化/直方图均衡（可选）
2. 对灰度图应用 `cv2.applyColorMap(gray, COLORMAP_JET/TURBO)` 形成伪彩
3. 可叠加等值线/ROI 标注，输出 heatmap 图像

> 代码现状：`process_media_file()` 目前对 LIGHT 模式会在原图上写 OSD 文本并保存 processed 图，但未显式 applyColorMap。若产品口径要求“伪彩热力图”，建议在 Python `LIGHT` 分支增加 applyColorMap 输出。

---

## 7. 回放与复盘设计 (Replay)

### 7.1 指标曲线联动
在详情弹窗中：
- 拉取 session 的 replayVideoUrl（签名后播放）
- 拉取 envTelemetry 点集并绘制折线
- 点击曲线点：`video.currentTime = offsetMs/1000`

该设计属于“时间基准对齐（timebase alignment）”，核心是 offsetMs 与录制起点 perf.now 对齐。

### 7.2 指标热力图（二维热力）
使用 ECharts heatmap 将：
- X 轴：时间 offset
- Y 轴：指标名称（Lux/均匀度/SVM/色温）
- Value：各指标值

用于快速识别“异常持续段、波动段、突变段”。

---

## 8. 导出设计 (Export)

### 8.1 Excel 导出
- 扫描记录导出：单条 BizEnvScan → 结构化字段
- 回放指标导出：envTelemetry 全量点集 → 可用于二次分析

### 8.2 PDF 导出
- 使用 html2canvas 对详情区域截图 → jsPDF 输出
- 导出前隐藏视频区域，保证报告稳定可复现

---

## 9. 异常处理与降级 (Resilience)
1. **Python 不可用**：实时采样忽略失败，不阻断会话；UI 展示“等待扫描”。
2. **OSS 私有资源不可访问**：签名失败回退 rawUrl，避免全白屏。
3. **LLM 不可用**：Java 后端/前端规则建议兜底（阈值驱动）。
4. **ECharts 容器尺寸为 0**：初始化带重试，避免 `Can't get DOM width/height`。

---

## 10. 安全与合规 (Security)
- Java 接口使用 `@PreAuthorize`（列表/导出/删除）进行权限控制。
- 资源访问采用 presigned URL，避免将私有 OSS 设为 public。
- 扫描数据按 userId 归属存储，避免越权访问与篡改。

---

## 11. 附录（常用表格）

### 11.1 数据字典（BizEnvScan：环境光扫描记录）
来源：`back/ruoyi-admin/src/main/java/com/ruoyi/detection/domain/BizEnvScan.java`

| 字段 | 类型 | 约束/枚举 | 含义 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| scanId | Long | PK | 扫描记录主键 | 自增/雪花，按数据库实现 |
| userId | Long | FK | 用户ID | 非管理员隔离依据 |
| sessionId | Long | 可空 | 关联会话ID | 实时监测回放绑定 BizMonitorSession |
| sceneType | String | 如 STUDY | 场景类型 | 学习/阅读/宿舍等业务场景 |
| avgLux | BigDecimal | >=0 | 平均照度（Lux） | OpenCV 灰度均值映射值（相对照度） |
| uniformity | BigDecimal | >=0 | 均匀度/离散度指标 | 当前实现为灰度标准差；建议后续归一化到 0..1 |
| svmIndex | BigDecimal | 0..1 | 频闪指数 | Pseudo-SVM V2（工程近似） |
| colorTemp | Integer | 1000..12000 | 相关色温（K） | 启发式估计（B/R比值） |
| originalUrl | String | URL | 原始环境图片 | OSS 私有对象，需签名访问 |
| heatmapUrl | String | URL | 伪彩热力图 | 由 Python processed_path 上传得到 |
| evalResult | String | 偏暗/过亮/适宜 | 评估结论 | 当前后端按 Lux 阈值生成，可扩展均匀度/频闪维度 |
| suggestion | String | 文本 | 整改建议 | LLM 优先，规则兜底 |
| scanTime | Date | - | 扫描时间 | 入库时间戳 |
| delFlag | String | 0/1 | 删除标识 | 逻辑删除 |

### 11.2 数据字典（环境光时序点 EnvTelemetry Point）
来源：前端上报结构（`scan/index.vue` → `bufferEnvTelemetry()`）

| 字段 | 类型 | 含义 | 说明 |
| :--- | :--- | :--- | :--- |
| sessionId | Long | 会话ID | 与回放视频绑定 |
| offsetMs | Integer | 相对起点偏移毫秒 | `performance.now()` 时间基准 |
| sampleTime | String | 采样时间 | 前端格式化时间字符串 |
| avgLux | Number | 照度 | 与 BizEnvScan avgLux 同口径 |
| uniformity | Number | 均匀度/离散度 | 与 BizEnvScan uniformity 同口径 |
| svmIndex | Number | 频闪指数 | 与 BizEnvScan svmIndex 同口径 |
| colorTemp | Number | 色温 | 与 BizEnvScan colorTemp 同口径 |

### 11.3 接口清单（Java 后端 / RuoYi）

| 模块 | 接口 | 方法 | 核心入参 | 核心出参 | 说明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 扫描记录 | `/detection/envscan/list` | GET | pageNum/pageSize | rows/total | 扫描历史分页 |
| 扫描记录 | `/detection/envscan/{scanId}` | GET | scanId | BizEnvScan | 单条详情 |
| 扫描记录 | `/detection/envscan` | POST | BizEnvScan | AjaxResult | 新增记录（前端实时结束后写入） |
| 扫描记录（专用） | `/detection/envscan/scan` | POST | EnvScanCreateReq | BizEnvScan | 支持 Base64 原图上传 + LLM 建议 |
| 删除记录 | `/detection/envscan/{scanIds}` | DELETE | scanIds[] | rows | 批量删除 |
| 文件深度分析 | `/detection/envscan/analyze/file` | POST | {originalUrl, sceneType} | BizEnvScan | Java 调 Python `/analyze/file`，生成 heatmapUrl 并落库 |
| 单帧分析 | `/detection/envscan/analyze/frame` | POST | {imageBase64,isQuick,saveRecord} | BizEnvScan/lightData | Java 调 Python `/analyze/frame`，可选择落库 |
| 回放上传 | `/detection/session/upload/{sessionId}` | POST | multipart(file) | url | 上传 webm 回放至 OSS 并写会话 |
| 会话开始 | `/detection/session` | POST | startTime | sessionId | 创建会话 |
| 会话结束 | `/detection/session/end/{sessionId}` | POST | sessionStats | BizMonitorSession | 结束会话并生成建议（若实现） |
| 时序上报 | `/detection/envTelemetry/report` | POST | {sessionId, points[]} | ok | 批量写入时序点 |
| 时序查询 | `/detection/envTelemetry/list` | GET | sessionId | rows | 回放曲线/热力图数据 |
| OSS 签名 | `/common/oss/getPresignedUrl` | GET | url | presignedUrl | 私有 OSS 访问签名 |

### 11.4 接口清单（Python 算法服务 / FastAPI）

| 接口 | 方法 | Query 参数 | Body | 返回 | 说明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `/health` | GET | - | - | status/stats | 健康检查与负载统计 |
| `/models` | GET | - | - | models[] | 本地模型列表（.pt） |
| `/model/switch` | POST | model_name | - | success/model_name | 支持虚拟模型 `OPENCV_LIGHT_FAST` |
| `/analyze/frame` | POST | detect_mode=LIGHT | image_base64/imageBase64 | status=ok + light 指标 | 实时采样接口（低时延） |
| `/analyze/file` | POST | detect_mode=LIGHT | {url} | processed_path + summary | 文件深度分析入口 |

### 11.5 非功能性指标与验收建议（NFR / Acceptance Checklist）

| 类别 | 指标 | 目标值（建议） | 验收方法 |
| :--- | :--- | :--- | :--- |
| 性能-实时 | LIGHT 单帧算法耗时 | < 10ms（Python 侧 execution_ms） | 调用 `/analyze/frame` 采样统计 |
| 性能-端到端 | 实时采样端到端延迟 | < 300ms（含网络/序列化） | 前端打点 + 后端日志 |
| 性能-导出 | PDF 导出耗时 | < 3s（典型 1 页） | 人工计时/自动化脚本 |
| 稳定性 | Python 高负载行为 | 可丢帧/不排队堆积 | 观察 dropped_ratio/engine_load（若启用） |
| 可用性 | Python 不可用降级 | UI 不崩溃、提示友好 | 断开 Python 服务验证 |
| 安全 | OSS 私有资源访问 | 必须签名可访问 | 未签名 URL 应不可直访 |
| 兼容性 | 浏览器兼容 | Chrome/Edge 最新版 | getUserMedia/MediaRecorder 验证 |
| 数据一致性 | 回放对齐 | 曲线点击跳转帧误差 ≤ 1s | 人工抽样验证 offsetMs 与视频时间 |
| 指标正确性 | Lux 变化趋势 | 与画面亮暗趋势一致 | 不要求绝对照度，仅要求相对趋势正确 |


