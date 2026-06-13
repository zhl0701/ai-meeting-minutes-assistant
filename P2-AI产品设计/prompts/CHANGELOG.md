# Prompt 版本变更日志

> 记录每次 Prompt 改动的**内容、理由、预期效果**。每次改动单独一条，标注日期和版本号。

---

## [Prompt 4 V1.0 — Prompt 工程诊断工具] — 2026-06-12

### 变更文件
- `v1/prompt_4_工程诊断.md`（新增，初始版本）
- `v1/prompt_4_few_shot_examples.json`（新增，V1.0 Zero-shot 空模板）

### 设计动机

Prompt 2 能告诉你「factual_accuracy = 2」，但不告诉你「为什么」和「怎么修」。Prompt 4 填补这个缺口——它是一个确定性的 Prompt 工程诊断系统，将 Prompt 2 的评分追溯到 Prompt 1 设计文档的具体缺陷位置，输出按 P0/P1/P2 优先级排序的修改方向建议。

### 核心机制

| 机制 | 说明 |
|------|------|
| **双模式** | Mode A：单样本深度诊断（逐 issue 排查，精确到 Prompt 1 的节/规则/示例）；Mode B：批量汇总诊断（跨样本找模式级缺陷，合并去重，输出修改路线图） |
| **七步结构化排除法** | 精确定位 → 规则覆盖 → 规则明确性 → 示例覆盖 → 规则冲突 → 格式约束 → 过度约束。每步判定通过/不通过，不通过即链终止并记录根因。禁止开放式推理 |
| **六类根因分类** | RC1 规则缺失 / RC2 规则模糊 / RC3 示例不足 / RC4 规则冲突 / RC5 格式约束弱 / RC6 过度约束，外加"执行不稳定"（非设计问题） |
| **三路径归因继承** | 继承 Prompt 2 的 error_attribution：model → 标准排查链（诊断 Prompt 1）；rubric → 评测标准诊断路径（诊断评测维度定义）；ambiguous → 双路径并行 |
| **方向级建议** | 不输出完整修改文本，输出「精确定位 + 方向描述 + 修改理由」三要素。颗粒度标准：30 秒可理解、5 分钟可定位、30 分钟可执行 |
| **P0/P1/P2 联动** | 优先级判定引用 Bad Case 分级标准；批量模式应用频率升级和多维度触发升级规则 |

### 输入材料（7 类）

| 编号 | 材料 | 用途 |
|------|------|------|
| M1 | Prompt 1 系统指令 | 检查规则覆盖、规则明确性、规则冲突 |
| M2 | Prompt 1 Few-shot 示例 | 检查示例覆盖 |
| M3 | Prompt 1 输出 Schema | 检查格式约束 |
| M4 | Prompt 2 系统指令 | 理解评测标准，区分 rubric 问题 |
| M5 | 评测维度定义 | rubric 归因时定位评测规则缺陷 |
| M6 | Bad Case 分级标准 | 根因严重度 → P0/P1/P2 优先级映射 |
| S1-S4 | 被测样本（原文+生成JSON+参考JSON+Prompt 2 评分） | Mode A 诊断对象 |

### Few-shot 策略

V1.0 采用 **Zero-shot** 模式。诊断任务的 few-shot 特别容易过拟合（编造的诊断案例格式对但逻辑错）。计划在首轮 8 样本全量评测 → Prompt 4 诊断 → 人工审核后，将修正过的真实案例沉淀为 V1.1 few-shot。

### 与 Prompt 1/2/3 的关联

- Prompt 4 的输入依赖 Prompt 2 的评测输出（5 维度得分 + error_attribution）
- Prompt 4 的诊断输出反馈到 Prompt 1 的迭代修改（修改方向建议）
- Prompt 4 不调用 Prompt 1/2/3，仅阅读它们的系统指令和输出作为诊断材料

### 预期效果
- **P0**：从「知道分数低」到「知道改哪里」——每条低分维度有对应的排查链和修改方向
- **P0**：Mode B 批量汇总识别跨样本系统性缺陷，避免单样本修补的碎片化
- **P1**：rubric/ambiguous 归因路径确保评测标准本身的问题也能被诊断和改进
- **P2**：V1.1 few-shot 沉淀后预期提升诊断一致性和准确率

### 回滚指引
- V1.0 为新增文件，不依赖其他模块变更。回滚只需删除 `prompt_4_工程诊断.md` 和 `prompt_4_few_shot_examples.json`

---

## [Prompt 1 V1.4 — 修复 BC1：deadline 规则歧义] — 2026-06-13

### 变更文件
- `v1/prompt_1_三模块提取.md`（V1.3→V1.4）

### 变更动机

Prompt 2 评测发现跨 5/5 Mode A 样本共 16 处 deadline field_error：模型系统性地将原文已明确的相对时间词（"尽快""会后""当天下午""一周内""周五前""下周""周二""周三前""周四""下周二""三天后"等）丢弃，统一替换为"待补充"。但模型对绝对/立即时间（"即日起"）能正确提取——S008 T10 的 2 处"即日起"均正确，精确定位了影响边界。

根因诊断为 **RC2: 规则模糊**（Bad Case 1）——Prompt 1 §行动项提取中"禁止推断相对时间（如'本周五'保持原样）"的表述存在正负混合歧义：主句"禁止推断相对时间"被模型解析为分类规则（相对时间→跳过→填"待补充"），而非处理规则（相对时间→保留原样，但禁止推断为绝对日期）。括号内的"本周五保持原样"澄清力度不足以纠偏。

### 变更明细

**§行动项 > 截止时间规则**——将单句正负混合表述拆分为两条独立规则：

| 旧（1 条） | 新（2 条） |
|-----------|-----------|
| `截止时间：仅提取原文明确出现的时间，禁止推断相对时间（如"本周五"保持原样），缺失时标注"待补充"` | (1) `截止时间——原文保留：原文 original_text 中出现的任何时间信息（无论绝对或相对、精确或模糊）必须原样填入 deadline 字段。即使原文时间词为"尽快/会后/回头再说"，也应原样填入而非替换为"待补充"` (2) `截止时间——禁推断：禁止将相对时间推断为绝对日期。原文时间词为相对时间时保持原样。缺失时标注"待补充"` |

**设计原则**：正面指令先入为主（"必须原样填入"），负面约束作为补充边界（"禁止推断为绝对日期"），消除模型优先响应否定指令的歧义。

### 预期效果
- **P0**：跨 5 样本 16 处 deadline field_error 清零，factual_accuracy 全面回升（S001 3→5, S002 4→5, S004 2→5, S006 3→5, S008 2→5）
- **P2**：模糊时间词（"尽快""会后"）将原样保留——虽不满足 Prompt 2 §3.5 可执行标准，但这是原文信息质量的客观限制，非模型错误

### 回滚指引
- 恢复 line 159：`截止时间：仅提取原文明确出现的时间，禁止推断相对时间（如"本周五"保持原样），缺失时标注"待补充"`
- 删除新增的第二条规则行

---

## [Prompt 1 V1.3 + Schema V1.3 — 三模块重命名 + 元信息层] — 2026-06-09

### 变更文件
- `v1/prompt_1_三模块提取.md`（由 `prompt_1_四要素提取.md` 重命名，V1.2→V1.3）
- `../输出Schema定义.json`（V1.2→V1.3）
- `v1/prompt_2_质量评测.md`（meeting_mode→extraction_mode 批量替换）
- `v1/few_shot_examples.json`（3个现有示例补全元信息 + 新增 Mode B 示例）
- `../../P1-产品发现/Prompt设计方案.md`（四要素→三模块引用更新）

### 变更动机

两个遗留问题：(1) "四要素"命名不精确——实际是三个顶层模块（摘要/议题深挖/时间线）；(2) 会议元信息（标题/时间/地点/参会人/主持人）未系统化——散落在内容各处，没有结构化的元信息层。

### 变更明细

#### 1. 命名修正

| 旧名 | 新名 | 适用范围 |
|------|------|---------|
| 四要素结构化提取 | 三模块结构化提取 | Prompt 1 标题、Prompt设计方案、Schema、CHANGELOG |
| 四要素模型 | 三模块结构（摘要层+议题深挖层+时间线层） | 全文档 |
| meeting_mode | extraction_mode | Schema、Prompt 1、Prompt 2（12处） |

> `extraction_mode` 命名理由：避免与用户可见的"会议类型"标签混淆。前者是内部提取策略信号，后者是用户自选的展示标签。

#### 2. 元信息层（Metadata Layer）

**输入侧**：Prompt 1 输入格式重构为「元信息（结构化字段）+ 转写文本（自由文本）」两部分。

| 字段 | 必填 | 类型 | 说明 |
|------|------|------|------|
| title | ✅ | string/null | 会议标题 |
| datetime | ✅ | string/null | 会议时间范围 |
| location | 选填 | string/null | 会议地点 |
| participants | ✅ | string[] | 参会人员列表 |
| host | 选填 | string/null | 主持人 |
| meeting_type | 选填 | enum/null | 用户自选标签（不影响系统逻辑） |

**输出侧**：JSON 新增顶层 `metadata` 对象，包含上述字段 + 两个系统自动字段：
- `extracted_speakers`：从转写文本自动提取的实际发言人
- `missing_fields`：必填但用户未填的字段名列表

**触发点 3 策略**：标题和时间必填但可跳过。跳过时在 Markdown 和 JSON 中展示占位提示 + `missing_fields` 标记。

#### 3. Mode B 示例

Few-shot 示例集从 3 个增至 4 个，新增 Mode B（培训分享会，discussion_driven）示例——验证 discussion_points + key_quotes 输出，以及空 decisions/action_items/risks 的正确行为。

### 预期效果
- **P0**：命名修正消除"四要素"的历史歧义
- **P0**：extraction_mode 与 meeting_type 语义解耦，避免"会议类型判断是否影响提取逻辑"的混淆
- **P0**：metadata 层使纪要具备完整可查询的元信息，`missing_fields` 驱动前端补全提示
- **P1**：Mode B 示例降低模型在非决策会议中强行构造输出的概率

### 回滚指引
- Prompt 1 文件名回滚：`git mv prompt_1_三模块提取.md prompt_1_四要素提取.md`，并回退内容到 V1.2
- Schema 回滚至 V1.2：恢复 `meeting_mode` 字段名，移除 `metadata`
- Prompt 2 回滚：`meeting_mode` ← `extraction_mode` 全局替换即可

---

## [Prompt 1 V1.2 + Prompt 2 V1.5 — 会议类型二分类] — 2026-06-09

### 变更文件
- `v1/prompt_1_四要素提取.md`（V1.1 → V1.2）
- `v1/prompt_2_质量评测.md`（V1.4 → V1.5）
- `../输出Schema定义.json`（V1.1 → V1.2）

### 设计动机

当前四要素模型对非决策导向会议（培训/分享/头脑风暴/信息同步）"一刀切"：要么输出空壳（用户觉得没干活），要么强行构造决策/行动项（幻觉）。V1.2 在 Prompt 1 Phase A 中嵌入一个轻量二分类判定，不增加 API 调用、不增加延迟。

### 核心变更：输出模式二分类

| 模式 | 判定条件 | 输出结构 |
|------|---------|---------|
| **Mode A**（decision_driven） | ≥2 次决策词 / ≥1 条任务分配 / 预算/资源决策 | 完整四要素模型（decisions + action_items + risks） |
| **Mode B**（discussion_driven） | 上述条件均不满足（默认） | 简化模式（discussion_points + key_quotes，decisions/action_items/risks 为空数组） |

### Prompt 1 变更明细

| 优先级 | 变更项 | 变更前 | 变更后 | 理由 |
|--------|--------|--------|--------|------|
| P0 | Phase A 步骤 | 4 步（扫读→目标→分块→摘要） | 5 步（扫读→目标→**模式判定**→分块→摘要） | 在分块前判定输出模式，后续 Phase B 按模式走不同提取逻辑 |
| P0 | Mode B 输出格式 | 无（所有会议走四要素） | 新增完整 Mode B 模板：Markdown（摘要+讨论要点+关键引述+时间线）+ JSON（discussion_points + key_quotes） | 非决策会议不再强行构造输出 |
| P1 | 闲聊兜底规则 | 手动触发"未形成明确结论" | 自动匹配 Mode B，按简化模式输出 | 统一处理路径 |
| P2 | JSON Schema | 无 meeting_mode 字段 | 新增 meeting_mode / mode_basis 必填字段；topic 级新增 discussion_points / key_quotes 可选字段 | 下游 Prompt 可感知输出模式 |

### Prompt 2 变更明细（V1.5）

| 优先级 | 维度 | 变更内容 |
|--------|------|---------|
| P0 | 全局 | 新增核心原则第 6 条：meeting_mode 感知——评测前读取 meeting_mode，Mode B 下切换评测标准 |
| P0 | topic_coverage | Mode B 评分锚定：不因 decisions/action_items/risks 为空扣分；改为基于 discussion_points 覆盖度 |
| P0 | factual_accuracy | Mode B 适配：改为检查 discussion_points + key_quotes 与原文一致性 |
| P0 | actionability | Mode B 自动满分：discussion_driven 会议不评估行动项 |
| P0 | consistency | Mode B 自动满分：无跨议题结论可检测 |
| P1 | structural_integrity | Mode B 特有检查：discussion_points 非空、key_quotes 截断规则 |

### Schema 变更明细（V1.2）

| 字段 | 类型 | 层级 | 必须 | 说明 |
|------|------|------|------|------|
| `meeting_mode` | enum | 顶层 | ✅ | `"decision_driven"` / `"discussion_driven"` |
| `mode_basis` | string(≤30) | 顶层 | ✅ | 模式判定依据 |
| `discussion_points` | string[] | topic | 否（Mode B 时预期非空） | 每条 1-100 字，2-5 条 |
| `key_quotes` | object[] | topic | 否（Mode B 时预期非空） | 每条含 quote(≤50字) + speaker |

### 预期效果
- **P0**：培训/分享/信息同步类会议不再产生"假决策"或空输出，用户体验从"没干活"或"编造"变为"准确的讨论要点"
- **P0**：Prompt 2 评测不再因会议类型不匹配而产生系统性低分（培训会不再因"无 decisions"被判 topic_coverage 低分）
- **API 调用次数**：不变（判定内嵌在 Prompt 1 Phase A）
- **延迟**：零增加

### 回滚指引
- Prompt 1 回滚至 V1.1：`git show b2922b3:P2-AI产品设计/prompts/v1/prompt_1_四要素提取.md`
- Prompt 2 回滚至 V1.4：`git show 1ae4c2d:P2-AI产品设计/prompts/v1/prompt_2_质量评测.md`
- Schema 回滚至 V1.1：同上思路恢复 `输出Schema定义.json`
- Mode B 标记向后兼容：即使 Prompt 2 不读取 meeting_mode，Mode B 输出的 decisions/action_items/risks 为空数组也符合 Schema 约束

---

## [Prompt 3 V1.1 + Few-shot Examples] — 2026-06-09

### 变更文件
- `v1/prompt_3_同会议记忆.md`（新增，初始版本）
- `v1/prompt_3_few_shot_examples.json`（新增）

### 设计概要

Prompt 3 是**会议上下文关联分析引擎**，在单次会议内部识别议题之间的"正向信息延续关系"，生成用户记忆提示。核心理念：只识别正向关联（任务延续 / 决策引用 / 概念共指），不处理冲突（交给 Prompt 2），严格限定本次会议，宁可漏报不可误报。

### 核心机制

| 机制 | 说明 |
|------|------|
| **三种关联类型** | task_continuation（任务跟进）/ decision_reference（决策引用）/ concept_coreference（概念共指） |
| **强/弱关联分级** | 强关联需显式引用证据，弱关联仅语义推断（概念共指例外：仅允许强关联） |
| **四类禁止行为** | 关键词共现、隐性推断、冲突型关系、跨会议关联 |
| **长会议距离衰减** | 间隔 > 5 议题须双重证据：显式指代词 或 硬实体精确匹配 + 明确语义承接 |
| **Phase A/B/C 执行流程** | 索引构建（复用 Prompt 1 输出）→ 扫描 i<j → 去重/去弱/去冲突/截断 |
| **输出排序** | 强优先弱 → type 优先级 → source_topic_id 升序，最多 8 条 |
| **置信度新增** | 强 + 显式引用 → 高；强 + 语义推断 → 中；弱关联不输出 |
| **hint_text 模板化** | 三种类型各有固定模板，统一前端展示格式 |

### 示例覆盖（8 个）

| 示例 | 测试目标 | 关键场景 |
|------|---------|---------|
| 1 | 任务延续强+弱对比 | T2 任务被 T3 强引用（任务名+负责人），被 T4 弱提及（仅负责人+时间）→ 同一输出中区分强弱 |
| 2 | 决策引用强关联 | T3 明确说"按议题1的预算50万"，显式引用编号+数字 |
| 3 | 决策引用弱关联 | T3 说"框架升级后 SSR..."，未提 React 18，语义依赖但无显式引用 |
| 4 | 概念共指强关联 | "Q3大促" = "第三季度营销活动"，T3 中移除显式提示词（原版'Q3大促的预算'） |
| 5 | 禁止：关键词表面重叠 | 同一角色名"测试"出现在两个不相关任务中 → 空数组 |
| 6 | 禁止：决策冲突不识别 | T1 50万 vs T2 80万 → Prompt 3 输出空数组，交给 Prompt 2 consistency |
| 7 | 长会议通过 | 间隔 6 个议题，50万精确匹配 + 明确语义承接 → 输出 |
| 8 | 长会议拒绝 | 间隔 6 个议题，50万出现但属不同项目 → 空数组 |

### V1.1 Few-shot 修订记录（相比用户原版 7 个示例）

| 优先级 | 涉及示例 | 修正内容 |
|--------|---------|---------|
| P0 | 示例 7 | Schema 违规修复：T2-T8 补全所有必填字段（importance/time_range/discussion_summary/risks），与 `输出Schema定义.json` 契约完全一致 |
| P0 | 新增 3 | 决策引用弱关联示例：T1 决定 React 18，T3 讨论"框架升级后的 SSR 方案"未提 React 18 → 弱关联。语义绑定证据充分但无显式引用 |
| P0 | 新增 8 | 长会议拒绝示例：T1 营销活动 50 万，T8 新项目 50 万 → 硬实体表面匹配但语义无承接 → 拒绝输出。与示例 7 形成通过/拒绝对比 |
| P1 | 示例 1 | 原示例 1+2 合并为强+弱对比 → 节省 ~50% token 的同时提升教学效果（同一上下文对比强弱判定） |
| P1 | 示例 5/6 | 重命名明确化：5→"禁止行为：关键词表面重叠（同一角色名，不同任务）"；6→"禁止行为：决策冲突不识别（交给 Prompt 2 consistency）" |
| P2 | 示例 4 | 概念共指难度提升：移除 T3 原文中"Q3大促的预算里应该含了"这句显式提示词，让模型完全依赖"第三季度营销活动"↔"Q3大促"的语义等价判断 |
| P2 | 全部 | `why_this_type` / `why_not_alternative` 字段统一化：替代原版不统一的 `why_not_task_continuation`/`why_not_strong`/`why_not_more` 等命名 |
| P2 | usage | Assistant 消息仅输出纯 JSON：移除原版 `关键判定：<example.key_judgment>` 文本追加，避免模型学会在 JSON 后输出解释文本 |
| P2 | 全部 | Prompt 1 输出完整化：所有示例的 `input_prompt1_output` 补全必填字段，符合 Schema 契约 |

### 与 Prompt 1/2 的关联
- Prompt 3 输入依赖 Prompt 1 的 JSON 输出（`topics[].decisions[]` / `action_items[]` 作为 Phase A 索引构建的数据源）
- Prompt 3 不处理冲突（预算矛盾/方案推翻 → Prompt 2 consistency 负责），与 Prompt 2 形成"正向关联 vs 负向冲突"的功能分工
- Prompt 2/3 独立并行运行（输入均为原文 + Prompt 1 JSON），不互相依赖

### 预期效果
- **P0**：Schema 合规确保 Few-shot 示例与格式校验层的契约一致，模型学习到正确的输入格式
- **P0**：决策引用弱关联 + 长会议拒绝示例填补关键边界盲区（原版仅覆盖"通过"路径）
- **P1**：示例 1 合并节省 token，同时增强教学效果（同上下文对比 > 两个独立示例）
- **P2**：移除 assistant 消息中的解释文本，消除模型学习到输出废话的风险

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
