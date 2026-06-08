# Prompt 版本变更日志

> 记录每次 Prompt 改动的**内容、理由、预期效果**。每次改动单独一条，标注日期和版本号。

---

## [Prompt 2 V1.4 Few-shot Examples] — 2026-06-08

### 变更文件
- `v1/prompt_2_few_shot_examples.json`（新增）

### 示例覆盖（7 个）

| 示例 | 测试目标 | 关键场景 |
|------|---------|---------|
| 1 | 合理归纳不扣分 | 「延后到双11」→「618暂停拼团」= 状态强度未变 |
| 2 | omission 归类 | Risk 遗漏 → topic_coverage 扣分，factual_accuracy 保持 5 |
| 3 | 双重扣分禁止 | 80万→60万 → 只扣 factual_accuracy，不重复扣 structural/consistency |
| 4 | rubric 边界 | 「评估B模块」≠「做B模块」= 语义等价规则不够精确 |
| 5 | ambiguous 边界 | 「可能要评估」= 决策 vs 建议的判定分歧，含两种对立观点完整推理 |
| 6 | actionability | owner=「待补充」+ deadline=「尽快」+ 任务不可执行 → 3 项叠加取 2 分 |
| 7 | consistency | T1 预算 50 万 vs T2 方案 80 万 → factual 各 5 分但 consistency = 2 |

### V1.4 修正记录（相比用户原版 5 个示例）

| 优先级 | 示例 | 修正内容 |
|--------|------|---------|
| P0 | 示例 2 | omission 从 factual_accuracy 移至 topic_coverage：factual_accuracy 5→5，topic_coverage 5→4 |
| P0 | 示例 3 | structural_integrity 4→5（不重复扣分）；JSON 补全 time_range/discussion_summary |
| P1 | 示例 1 | original_quote 从「运营：建议延后到双11」改为「项目经理：好，那618阶段先不做拼团」 |
| P2 | 示例 4 | 补充 actionability 判定说明（owner=待补+deadline=待补→actionability≤4） |
| P2 | 示例 5 | 新增两种对立观点的完整展示（含各自评分和推理链） |
| P2 | 新增 6 | actionability 维度独立示例 |
| P2 | 新增 7 | consistency 作为主扣分维度的跨 topic 预算矛盾示例 |

---

## [Prompt 2 V1.4] — 2026-06-08

### 变更文件
- `v1/prompt_2_质量评测.md`（新增，初始版本）

### 设计概要

Prompt 2 是一个**确定性评测系统**，对 Prompt 1 的 JSON 输出进行 5 维度打分。核心理念：最小化语义解释空间，每条扣分可溯到原文证据。

### 核心机制

| 机制 | 说明 |
|------|------|
| **5 维度独立评分** | topic_coverage（召回）/ factual_accuracy（精确）/ consistency（跨 topic 一致性）/ structural_integrity（结构合规）/ actionability（可执行性） |
| **双重扣分禁止** | 同一问题只扣一个主维度，按优先级链 `factual_accuracy > consistency > structural_integrity > actionability > topic_coverage` 确定 |
| **Consistency vs Accuracy 强分离** | 同一 topic 内矛盾 → Accuracy；跨 topic 矛盾 → Consistency |
| **错误归因三分类** | model（明确事实错误）/ rubric（规则问题）/ ambiguous（无法判断），默认归因为 model |
| **禁止新增 judge** | 不依赖二次 LLM 判断链 |

### V1.4 修订记录（定稿修订）

| 优先级 | 变更项 | 说明 |
|--------|--------|------|
| P0 | omission 归类修正 | omission_error 从 factual_accuracy 移至 topic_coverage——遗漏是召回问题，不是精确问题 |
| P0 | 评分锚定标准 | 5 个维度各补充 5/4/3/2/1 分的完整锚定描述 |
| P0 | structural 改为起点+降级模式 | 起点 5 分，逐项降级。新增 `ceiling_applied` 字段记录触发的上限 |
| P1 | 归因偏见矫正 | 举证义务反转——默认归因为 model，rubric/ambiguous 须满足硬门槛条件 |
| P1 | owner 规则双重用途说明 | 注明此规则同时检查 factual_accuracy 和 Prompt 1 合规性 |
| P2 | 重复内容去重 | 2.1 节与第六节合并（改为引用） |
| P2 | Schema 完整示例 | 从空对象 `{}` 补全为带真实数据的完整示例 + 字段约束表 |
| P2 | topic_coverage 精确覆盖判定 | 补充"已覆盖"的充要条件：topic_name 匹配 + 至少一项决策/行动项/风险 |

### 与 Prompt 1 的关联
- Prompt 2 的输入依赖 Prompt 1 的 JSON 输出（经格式校验层校验后传入）
- Prompt 2 的 factual_accuracy 检查 Prompt 1 的提取规则合规性（如角色名处理、原文引用）
- Prompt 2 的 error_attribution 为 Prompt 1 迭代提供方向信号

---

## [V1.1] — 2026-06-07

### 变更文件
- `v1/prompt_1_四要素提取.md`（修订）
- `v1/few_shot_examples.json`（新增）
- `../输出Schema定义.json`（新增）

### 变更内容

| 编号 | 优先级 | 变更项 | 变更前 | 变更后 | 理由 |
|------|--------|--------|--------|--------|------|
| P0 | 🔴 架构 | 输出格式 | 仅 Markdown，JSON 由前端解析 Markdown 生成 | Markdown + JSON 双格式输出，`---JSON---` 分隔。JSON 为系统真值，不一致时以 JSON 为准 | Markdown 解析不可靠（格式漂移），解析错误会污染 Prompt 2 的评测输入。直接输出 JSON 保证下游数据质量 |
| P1 | 🟡 结构 | 执行流程 | 无明确执行顺序，模型自行判断 | 增加 Phase A（理解与分块）+ Phase B（逐议题深挖）两阶段标记，要求逐议题完成全部 5 个步骤后再处理下一个 | 降低长会议的尾部议题质量衰减。Phase 标记也为后续拆分独立调用预留空间 |
| P2 | 🟢 工程 | Few-shot 示例位置 | 示例嵌入 System Prompt 正文（~2000 token） | 示例分离到 `few_shot_examples.json`，以 messages 数组形式在 API 调用时传入 | 减少 System Prompt 的注意力稀释；对话形式的示例风格遵循度通常更高；方便独立维护和增删示例 |
| P3-1 | 🟢 语义 | 重要性标注命名 | `[风险]` 作为重要性标签 | 改为 `[待关注]` | `[风险]` 与议题内的"风险/Open Question"字段重名，造成歧义 |
| P3-2 | 🟢 功能 | 时间线展示逻辑 | 默认展示前 3 个关键事件 | 默认展示最重要的 3 个事件，优先级：决策节点 > 行动项节点 > 风险节点 > 话题转换 | 部分会议前 3 个事件都是话题切换，决策节点反而被隐藏 |
| P3-3 | 🟢 边界 | 闲聊会议兜底 | 无明确规则 | 新增：全文未识别到任何决策/行动项/风险时，摘要说明"未形成明确结论"，议题列表仅保留讨论摘要，不强行构造输出 | 覆盖真实场景中的跑题/闲聊会议 |

### 预期效果
- **P0**：Prompt 2 评测输入从"Markdown 解析的 JSON"变为"Prompt 1 直接输出的 JSON"，消除解析错误源
- **P1**：尾部议题（T5+）的字段完整率预期提升，评测时将关注此指标
- **P2**：不影响输出质量，提升 API 调用的组织清晰度
- **P3**：细节打磨，无量化预期

### 回滚指引
- 如需回滚至 V1.0，恢复 `v1/prompt_1_四要素提取.md` 的 Git 历史版本即可
- `few_shot_examples.json` 和 `输出Schema定义.json` 是 V1.1 新增文件，V1.0 不依赖它们

---

## [V1.0] — 2026-06-07

### 变更文件
- `v1/prompt_1_四要素提取.md`（初始版本）

### 变更内容
基于 PRD V1.2 创建初版 Prompt 1（四要素结构化提取），包含：
- 角色定义（信息提取器，非摘要生成器）
- 输出结构（四要素模型：摘要 / 议题列表 / 决策+置信度 / 行动项+三要素 / 风险）
- 提取规则 12 条（口语化处理、议题聚类、模糊表达零推测、反讽识别、无关内容过滤等）
- 3 个 Few-shot 示例（标准 / 口语化 / 边界案例）
- Markdown 输出格式

### 设计原则
- 零推测：缺失要素标"待补充"，禁止推断
- 防幻觉：每个决策必须有原文引用，无依据时置信度强制"低"
- 保守策略：宁可漏报不可误报

---

*格式说明：每次变更按「变更文件 + 变更表格 + 预期效果 + 回滚指引」记录。改动前先评估，改动后追记实际效果。*
