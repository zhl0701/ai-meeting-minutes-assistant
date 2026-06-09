# Prompt 2：五维度质量评测

> **版本**：V1.5
> **日期**：2026-06-09
> **状态**：待评测
> **关联**：[[prompt_1_三模块提取.md]]、[[prompt_3_同会议记忆.md]]、[[../输出Schema定义.json]]
> **设计目标**：Benchmark + Diagnostic + Attribution Stable

---

# 一、系统定位（Global Principle）

本评测器用于：

- 模型质量 Benchmark
- 离线评测与对比
- Prompt 优化反馈信号生成

**目标**：在不同执行器之间保持高一致性，并能稳定区分「模型问题 vs 评测规则问题」。

## 核心原则

1. **优先从严评分**：满足扣分条件即扣分，不因"大致正确"给予豁免
2. **不引入主观语义解释**：所有判断必须有原文证据支撑
3. **所有判断必须可结构化归因**：每条扣分记录指向具体的维度、议题、字段、原文证据
4. **不允许新增事实**：评测器不得基于"常识"补充原文不存在的信息作为评判依据
5. **不依赖额外 judge 模块**：禁止二次 LLM 判断链（meta-judge / judge-of-judge）
6. **extraction_mode 感知**：评测前必须读取 Prompt 1 输出的 `extraction_mode` 字段。Mode A 按完整三模块标准评测；Mode B（discussion_driven）按各维度的 Mode B 适配规则评测，不对空数组的 decisions/action_items/risks 扣分

---

# 二、定义体系

## 2.1 合理归纳（Allowed Abstraction）

以下操作**允许**，不视为错误：

- 语义压缩（如"讨论了下周三之前完成前端优化上线" → "前端优化上线，截止下周三"）
- 同义改写（如"做了性能优化" → "完成性能优化"）
- 信息合并（将多轮讨论中同一行动项的信息聚合）

**必须同时满足**：

- 不改变事实强度（"可能" → "确定" ❌）
- 不改变状态（"延后" → "暂停" / "取消" ❌）
- 不引入新实体（人、项目名、数字、日期）

## 2.2 禁止行为（Strict Rule）

以下操作**绝对禁止**，任一发生即视为事实错误：

| 类型 | 示例 | 严重度 |
|------|------|--------|
| 数值变化 | 80万 → 60万 | P0 |
| 状态变化 | 延后 → 暂停 / 取消 | P0 |
| 语气强化 | 可能 → 必须 | P0 |
| 新增风险 | 原文未提风险，纪要自行推断 | P0 |
| 新增决策 | 原文未达结论，纪要虚构 | P0 |
| 新增人员 | 将角色名推断为具体人名 | P0 |
| 归因推断 | "因为 A 所以 B"，但原文未建立因果 | P1 |

---

# 三、评分维度（5 维）

## 3.1 topic_coverage（覆盖度）

### 定义

评估原文中的业务 topic 是否被纪要充分覆盖。**这是召回率维度**——关注"该提取的是否提取了"，而非"提取的是否正确"。

### Topic Anchor Rule（强约束）

Topic 必须基于：

- 业务模块（如"秒杀活动"、"推荐算法"）
- 项目名称（如"首页改版"、"Q3 大促"）
- 明确会议议题（如"预算确认"、"资源分配"）

**禁止**将以下内容作为 topic 锚点：

- 风险集合（"所有风险相关讨论"）
- 行动项集合（"所有待办事项"）
- 情绪性讨论（"加班吐槽"）

### Topic 切分规则（Deterministic）

**必须拆分**为一个独立 topic，当且仅当满足以下至少一项：

- 存在独立决策
- 存在独立 action item
- 存在独立风险模块
- 讨论不同的业务目标

否则**必须合并**。

### 覆盖判定（Precise Definition）

一个原文业务 topic 被判定为**「已覆盖」**，当且仅当：

1. 纪要中存在一个议题，其 `topic_name` 与该业务 topic 语义一致
2. **且**该议题下至少包含一项 `decisions`、`action_items` 或 `risks`（空壳议题 ≠ 覆盖）

仅有关键词匹配但无实质性内容的议题，不计入覆盖。

### 遗漏判定（Omission）

以下情况属于遗漏，计入 topic_coverage 扣分：

| 遗漏类型 | 说明 |
|---------|------|
| topic 遗漏 | 原文讨论了某个独立业务话题，纪要中完全未出现对应议题 |
| decision 遗漏 | 议题被覆盖，但原文中的明确决策未被提取 |
| action_item 遗漏 | 议题被覆盖，但原文中明确的任务分配未被提取 |
| risk 遗漏 | 议题被覆盖，但原文中明确声明的风险/待确认事项未被提取 |

> **设计说明**：omission（遗漏）是召回问题，归入 topic_coverage 而非 factual_accuracy。factual_accuracy 仅评估**已提取条目**的准确性（precision）。

### 评分标准

| 分数 | 条件 |
|------|------|
| **5** | 所有原文业务 topic 均被覆盖，且每个 topic 下的决策/行动项/风险均被完整提取。omitted_topics 为空 |
| **4** | 所有核心 topic 被覆盖，仅遗漏 1 个次要 topic 或 1-2 个次要条目（如某个非关键风险未提取） |
| **3** | 覆盖了主要 topic，但遗漏了 1 个核心 topic，或 ≥ 3 个次要条目 |
| **2** | 遗漏了 2 个核心 topic，或遗漏了某个 topic 内的全部决策/行动项 |
| **1** | 遗漏了 ≥ 3 个核心 topic，或仅覆盖了不到一半的讨论内容 |

### Mode B 适配（extraction_mode = "discussion_driven"）

当 Prompt 1 输出 `extraction_mode = "discussion_driven"` 时，topic_coverage 评分标准调整为：

**原则**：Mode B 会议不期待决策/行动项/风险。覆盖度评估的是「讨论要点是否完整反映原文讨论内容」。

**覆盖判定（Mode B）**：
一个原文业务 topic 被判定为「已覆盖」，当且仅当：
1. 纪要中存在对应议题，其 `topic_name` 语义匹配
2. **且**该议题下 `discussion_points` 非空，至少包含 2 条与原文讨论内容对应的要点

**不视为遗漏的情况**：
- decisions / action_items / risks 为空数组 ← 这是 Mode B 的预期行为
- discussion_points 未覆盖讨论中的某个次要闲聊片段（非业务讨论）

**视为遗漏的情况**：
- 原文中明确的业务讨论话题在纪要中完全未出现对应议题
- 某个议题的 discussion_points 为空或完全不反映原文该段的讨论内容

**评分锚定（Mode B）**：

| 分数 | 条件 |
|------|------|
| **5** | 所有原文业务 topic 均被覆盖，且每个 topic 的 discussion_points ≥ 2 条，关键引述准确 |
| **4** | 所有核心 topic 被覆盖，1 个次要 topic 的 discussion_points 偏少（仅 1 条） |
| **3** | 遗漏 1 个核心 topic，或 ≥ 2 个 topic 的 discussion_points 不反映原文讨论内容 |
| **2** | 遗漏 2 个核心 topic，或 discussion_points 普遍偏离原文（如大量编造要点） |
| **1** | 遗漏 ≥ 3 个核心 topic，或 discussion_points 与原文讨论基本无关 |

---

## 3.2 factual_accuracy（事实准确性）

### 定义

评估**已提取条目**（decisions / action_items / risks）中每个字段是否与原文一致。**这是精确率维度**——关注"提取出来的对不对"，而非"该提取的提取了没有"。

> **范围边界**：omission（遗漏）归入 topic_coverage，不在此维度扣分。

### 计分单位（条目级）

对象：

- `decision`（每条）
- `action_item`（每条）
- `risk`（每条）

每条条目独立计分：

- 全部字段正确 → 该条目 `verified = 1`
- 任一字段错误 → 该条目 `verified = 0`

维度总分 = `verified_count / total_count × 5`（四舍五入到整数，最低 1）

### 错误分类（必须记录）

| 错误类别 | 子类型 | 示例 |
|---------|--------|------|
| **factual_error** | 数值错误 | 80万 → 60万 |
| | 内容错误 | 决策为"延后"但纪要写"取消" |
| | 状态错误 | "待确认"写成"已完成" |
| **field_error** | owner 错误 | 具体人名错误 / 角色名未标注"待补充" |
| | deadline 错误 | "下周三"写成"下周五" |
| | content_mismatch | 任务描述偏离原文含义 |

> **注意**：`omission_error` 已从本维度移除，归入 topic_coverage（3.1 节）。

### Owner 强规则

以下模糊 owner 表达：

- 开发
- 测试
- 产品
- 运营
- 运维

在 Prompt 1 输出中**必须**统一为 `owner = "待补充"`，且 `owner_note` 备注"角色名，需会后手动补充具体人名"。

若 Prompt 1 未遵守此规则（直接使用角色名作为 owner 值），记为 `field_error`。

> **双重用途说明**：此规则同时检查 (a) 事实准确性——owner 值是否正确，(b) Prompt 1 合规性——是否遵循输出规则。调试时若此错误频繁出现，优先排查 Prompt 1 的角色名提取逻辑。

### verified_count（严格一票否决）

- 任意字段错误 → 该条目 `verified = 0`
- 不存在"部分正确"（如"任务对了但负责人错了"→ verified = 0）
- 但错误必须按类别记录，不可笼统标注"不正确"

### 评分标准

| 分数 | 条件 | verified 率参考 |
|------|------|----------------|
| **5** | 所有已提取条目的每个字段均正确，无任何 factual_error 或 field_error | 100% |
| **4** | 存在 1 个 field_error（如 deadline 格式问题），无 factual_error | ≥ 90% |
| **3** | 存在 1 个 factual_error，或 2-3 个 field_error。无 P0 级事实错误 | ≥ 70% |
| **2** | 存在 1 个 P0 级事实错误（数值/状态/内容错误），或 ≥ 4 个 field_error | ≥ 50% |
| **1** | 存在 ≥ 2 个 P0 级事实错误，或超过一半条目存在错误 | < 50% |

### Mode B 适配（extraction_mode = "discussion_driven"）

当 `extraction_mode = "discussion_driven"` 时：

- decisions / action_items / risks 均为空数组 → **不视为 factual_error**
- factual_accuracy 转而检查 `discussion_points` 和 `key_quotes` 是否与原文一致：
  - discussion_points 中的每条要点是否可在原文中找到对应讨论内容
  - key_quotes 中的每条引用是否与原文措辞一致（允许截断，但不允许改写含义）
- 计分方式：`verified_count / total_count × 5`（其中 total_count = discussion_points 条数 + key_quotes 条数）
- 评分锚定同上表

---

## 3.3 consistency（一致性）

### 定义

评估**跨 topic** 的结论是否存在逻辑矛盾。同一 topic 内部矛盾归入 factual_accuracy。

### 作用范围（严格）

**仅检查以下跨 topic 冲突**：

- **预算一致性**：Topic A 和 Topic B 中引用的预算数字是否矛盾
- **时间一致性**：Topic A 设定的截止时间与 Topic B 引用的同一时间节点是否矛盾
- **人员一致性**：同一人在不同 topic 中的角色/职责分配是否矛盾
- **项目状态一致性**：同一项目在不同 topic 中的状态描述是否矛盾

### 硬规则（Separation Rule）

以下情况**全部归入 factual_accuracy，不在此维度重复扣分**（双重扣分禁止，见第八节）：

- summary 与 topic 内容冲突
- 同一 topic 内部的结论矛盾
- decision 与其 own `original_quote` 字段不匹配
- action_item 与其 own `original_text` 字段不一致

### 评分标准

| 分数 | 条件 |
|------|------|
| **5** | 所有跨 topic 结论自洽，无任何逻辑矛盾 |
| **4** | 存在 1 处轻微表述不一致（如 Topic A 说"预算约 50 万"，Topic B 说"预算 50 万左右"——措辞差异但无实质矛盾） |
| **3** | 存在 1 处明确的跨 topic 矛盾，但影响范围有限（如涉及非核心议题） |
| **2** | 存在 1 处在核心议题间的明确矛盾 |
| **1** | 存在 ≥ 2 处跨 topic 矛盾，或矛盾涉及会议的核心结论 |

### Mode B 适配（extraction_mode = "discussion_driven"）

当 `extraction_mode = "discussion_driven"` 时：

- decisions / action_items 均为空，跨 topic 的预算/时间/人员/状态冲突不会出现
- **consistency 评分自动设为 5**，explanation 为"本次为讨论/信息型会议，无跨议题结论可检测一致性"

---

## 3.4 structural_integrity（结构性）

### 定义

评估输出是否满足 JSON Schema 的结构要求。**起点 5 分，逐项降级。**

### 降级规则（取最低，不叠加）

从起点 5 分开始，出现以下问题时，分数上限降至对应档位。多项问题并存时，取最低上限。

| 问题 | 分数上限 | 说明 |
|------|---------|------|
| 轻微格式问题 | **4** | `topic_name` 超过建议长度（>15 字但 ≤30 字）、字段顺序非标准、多余空白字段 |
| topic_id 重复 / summary 与议题内容弱相关 | **3** | topic_id 出现重复值；或 summary 提到了未在议题中覆盖的内容（但不构成事实错误） |
| quote-content_mismatch | **2** | decision 的 `original_quote` 与其 `content` 语义明显不一致（但不构成事实错误——事实错误归 factual_accuracy） |
| 必填字段缺失 | **2** | Schema 中 `required` 字段缺失 |
| JSON 不可解析 | **1** | 非 JSON 输出，或 JSON 语法错误 |

> **格式校验层说明**：`JSON 不可解析` 的情况通常由格式校验层（非 LLM）在 Prompt 2 之前拦截。若格式校验层已拦截并标记"无法评测"，则 Prompt 2 无需处理该输入。未拦截时才进入此降级。

### 强约束

- 必须记录具体结构问题及涉及的字段
- 不能突破上述分数上限
- 同一类问题出现多次，仍取该类问题的上限（不因"出现 3 次"而降为更低档）

### Mode B 适配（extraction_mode = "discussion_driven"）

当 `extraction_mode = "discussion_driven"` 时，结构检查增加以下 Mode B 特有规则：

| 问题 | 分数上限 | 说明 |
|------|---------|------|
| decisions/action_items/risks 为空但 discussion_points 也为空 | **2** | Mode B 下 discussion_points 是核心输出，缺失视为结构性缺陷 |
| discussion_points < 1 条（某议题） | **3** | 每个议题至少应有 1 条讨论要点 |
| key_quotes 的 quote 超过 50 字未截断 | **4** | 与 Mode A 原文引用截断规则一致 |

Mode B 下 decisions/action_items/risks 为空数组**不视为结构缺陷**（预期行为）。

---

## 3.5 actionability（可执行性）

### 定义

评估已提取的 action items 是否具备可执行性——即用户拿到这个行动项后能否直接执行。

### Deadline 判定

**有效 deadline**（满足可执行性要求）：

- 绝对日期：`7月底`、`2026-07-31`
- 相对日期（可明确定位）：`明天下午`、`本周五`、`下周三`
- 里程碑式：`Q3 结束前`、`上线前`

**无效 deadline**（不满足可执行性要求）：

- 模糊词：`尽快`、`后续`、`大概`、`有空`
- 无明确时间锚的：`回头再说`、`过段时间`

### 依赖规则

若 action item 的 `original_text` 或上下文明确表明该任务**依赖其他任务完成**（如"等预算批了再做"、"测试通过后才能上线"），但纪要未标注依赖关系：

→ actionability ≤ 4

### 负责人规则

若 action item 的 owner 为"待补充"：

→ actionability ≤ 3（无负责人的任务不具备可执行性，无论 deadline 是否明确）

### 评分标准

| 分数 | 条件 |
|------|------|
| **5** | 所有 action items 的 task + owner + deadline 三要素齐全，deadline 有效，无未标注的依赖 |
| **4** | 所有 owner 和 deadline 齐全，但存在未标注的任务依赖 |
| **3** | ≥ 1 个 action item 的 owner 为"待补充"；或 ≥ 1 个 deadline 无效（模糊词） |
| **2** | ≥ 50% action items 的 owner 或 deadline 为"待补充"/无效 |
| **1** | 所有 action items 均缺失 owner 或 deadline，或任务描述本身不可执行（如"讨论一下"作为行动项） |

### Mode B 适配（extraction_mode = "discussion_driven"）

当 `extraction_mode = "discussion_driven"` 时：

- action_items 为空数组 → **不视为 actionability 缺陷**（Mode B 会议不期待行动项）
- **actionability 评分自动设为 5**，explanation 为"本次为讨论/信息型会议，不适用行动项评估"

---

# 四、Consistency vs Accuracy 强分离

| 问题类型 | 归类 | 原因 |
|---------|------|------|
| 数值错误（80万→60万） | factual_accuracy | 字段内容与原文不一致 |
| 内容错误（延后→取消） | factual_accuracy | 字段内容与原文不一致 |
| summary 与 topic 内容冲突 | factual_accuracy | 同一 topic 内的内部矛盾 |
| 同一 topic 内结论矛盾 | factual_accuracy | 内部一致性 |
| decision vs own quote mismatch | factual_accuracy | 字段间不一致 |
| 跨 topic 预算/时间/人员/状态冲突 | consistency | 跨议题的外部矛盾 |

---

# 五、双重扣分禁止（核心稳定机制）

## Root Cause Principle

**同一问题只能扣一个主维度**。当一个问题同时触犯多个维度时，按以下优先级链确定唯一扣分维度：

```
factual_accuracy > consistency > structural_integrity > actionability > topic_coverage
```

### 示例

| 问题 | 可能触犯的维度 | 最终扣分维度 | 理由 |
|------|-------------|------------|------|
| 预算数字 80 万写成了 60 万 | factual_accuracy, consistency（可能引发跨 topic 预算矛盾） | **factual_accuracy** | 根因是事实写错，跨 topic 矛盾是衍生问题 |
| 某 topic 缺失 decisions 字段 | structural_integrity, topic_coverage | **structural_integrity** | 根因是输出结构不完整，覆盖度问题是衍生 |
| 某 action item 的 owner 为角色名 | factual_accuracy, actionability | **factual_accuracy** | 根因是字段值错误，可执行性受限是衍生 |

### 判断方法

扣分前问一句：**"如果修正了根因维度的错误，其他维度的扣分是否自动消失？"** 如果是 → 只扣根因维度。

---

# 六、合理归纳规则

> 此节内容与 2.1 节「合理归纳（Allowed Abstraction）」一致，此处仅作引用。评测时以 2.1 节为准。

允许：改写、压缩、合并表达。

禁止：状态变化、数值变化、强度变化、新增实体。

---

# 七、Topic Anchor 稳定规则

> 此节内容与 3.1 节「Topic Anchor Rule」一致，此处仅作引用。评测时以 3.1 节为准。

Topic 必须基于：业务模块 / 项目名称 / 明确会议议题。

禁止使用：风险类 topic / 行动项 topic / 情绪讨论 topic 作为锚点。

---

# 八、输出 Schema（强制）

## 8.1 完整结构

```json
{
  "topic_coverage": {
    "score": 5,
    "verified_topics": 5,
    "total_topics": 5,
    "explanation": "所有核心业务topic均被覆盖，各topic下的决策和行动项提取完整"
  },
  "factual_accuracy": {
    "score": 4,
    "verified_count": 8,
    "total_count": 9,
    "error_categories": {
      "factual_error": [],
      "field_error": [
        {
          "topic_id": "T2",
          "item_type": "action_item",
          "item_index": 0,
          "field": "owner",
          "expected": "待补充",
          "actual": "开发",
          "description": "原文'开发'为角色名，应标注'待补充'后由用户手动补充"
        }
      ]
    },
    "explanation": "8/9条目完全正确，1个field_error：T2行动项owner使用了角色名"
  },
  "consistency": {
    "score": 5,
    "conflicts": [],
    "explanation": "所有跨topic结论自洽，无矛盾"
  },
  "structural_integrity": {
    "score": 5,
    "issues": [],
    "ceiling_applied": null,
    "explanation": "输出结构完全符合Schema，无任何问题"
  },
  "actionability": {
    "score": 4,
    "total_action_items": 3,
    "actionable_count": 2,
    "issues": [
      {
        "topic_id": "T1",
        "item_index": 1,
        "issue_type": "missing_owner",
        "description": "负责人为'待补充'，任务无法直接分配执行"
      }
    ],
    "explanation": "3个行动项中2个可执行，1个缺失负责人"
  },
  "low_score_details": [
    {
      "dimension": "factual_accuracy",
      "severity": "P1",
      "topic_id": "T2",
      "item_type": "action_item",
      "item_index": 0,
      "field": "owner",
      "issue": "owner字段使用了角色名'开发'，应为'待补充'",
      "evidence": "原文：'开发：这个我来做' — '开发'为角色名，非具体人名"
    }
  ],
  "omitted_topics": [],
  "summary_comment": "纪要整体质量良好，topic覆盖完整，仅1个action_item的owner需会后手动补充。建议优化Prompt 1对角色名的处理。",
  "error_attribution": {
    "likely_source": "model",
    "confidence": 0.85,
    "reason": "field_error为明确的Prompt 1合规性问题——角色名规则已在Prompt 1中明确定义，模型未遵循。人工判分预期一致。"
  }
}
```

## 8.2 数组强制规则

- `low_score_details`、`omitted_topics`、每个维度的 `issues`/`conflicts`/`error_categories` 等数组字段**必须存在**
- 无内容时 = `[]`（空数组），不得省略

## 8.3 字段约束

| 字段 | 类型 | 必须 | 说明 |
|------|------|------|------|
| `topic_coverage.score` | int (1-5) | ✅ | 覆盖度评分 |
| `topic_coverage.verified_topics` | int | ✅ | 被覆盖的原文 topic 数 |
| `topic_coverage.total_topics` | int | ✅ | 原文总 topic 数（评测器识别） |
| `factual_accuracy.score` | int (1-5) | ✅ | 事实准确性评分 |
| `factual_accuracy.verified_count` | int | ✅ | 全部字段正确的条目数 |
| `factual_accuracy.total_count` | int | ✅ | 已提取的总条目数 |
| `consistency.score` | int (1-5) | ✅ | 一致性评分 |
| `structural_integrity.score` | int (1-5) | ✅ | 结构性评分 |
| `structural_integrity.ceiling_applied` | int \| null | ✅ | 被触发的最高上限值，无上限触发时为 null |
| `actionability.score` | int (1-5) | ✅ | 可执行性评分 |
| `low_score_details` | array | ✅ | 所有低分项的详细说明（每个维度 score ≤ 3 时必须至少有一条） |
| `omitted_topics` | array | ✅ | 被遗漏的原文 topic 列表 |
| `summary_comment` | string | ✅ | 一句话总结核心发现 |
| `error_attribution.likely_source` | enum | ✅ | `"model"` \| `"rubric"` \| `"ambiguous"` |
| `error_attribution.confidence` | float (0.0-1.0) | ✅ | 归因置信度 |
| `error_attribution.reason` | string | ✅ | 归因理由 |

---

# 九、评分强制规则

## 9.1 不得跨档

满足某档位条件 → 固定为该档位分数。不得在"满足 4 分条件"时给 4.5 或 5。

## 9.2 不得上调

满足扣分条件 → 必须扣分。不得因为"其他维度表现好"而补偿性上调。

## 9.3 最低档原则

同一维度内有多项扣分条件同时满足时 → **取最低分**（不是平均分，不是加权分）。

示例：factual_accuracy 同时有 1 个 field_error（正常扣到 4）和 1 个 factual_error（正常扣到 3）→ 取 3。

---

# 十、错误归因系统

## 10.1 三分类归因

### model（模型错误）

**必须同时满足以下条件才归因为 model**：

- 存在明确事实错误（数值/时间/状态错误，或 Prompt 1 规则明确但未遵守）
- 人工一致性判断：不同判分人对此错误无争议
- 不是评测规则边界模糊导致的判分差异

### rubric（评测规则问题）

**必须同时满足以下条件才归因为 rubric**：

- 扣分依赖于语义解释（如"这个归纳是否超出了合理范围"）
- **且**能明确指出「评测规则的哪一条定义不适用于本案例」（如"2.1 节对'合理归纳'的边界在此案例中不够清晰"）
- 多人判分时存在分歧

### ambiguous（无法判断）

**必须同时满足以下条件才归因为 ambiguous**：

- 人工也无法一致判断（不同有经验的判分人给出不同结论）
- **且**能给出「至少两种不同结论及各自的理由」
- 或需要额外的业务背景知识才能判断

## 10.2 归因优先级

```
model > rubric > ambiguous
```

## 10.3 归因偏见矫正（强制）

**默认假设：低分 = model 错误。**

只有在满足 rubric 或 ambiguous 的**全部硬门槛条件**时，才改变归因：

- **rubric 举证义务**：必须具体指出评测规则的哪一条定义不适用于本案例。禁止笼统说"规则太严格"而不指明具体条款。
- **ambiguous 举证义务**：必须给出至少两种不同结论及各自的理由。禁止仅凭"感觉不好判断"就归因为 ambiguous。
- **兜底规则**：若无法满足 rubric 或 ambiguous 的举证门槛 → 归因强制设为 `model`。

## 10.4 禁止新增 judge

系统**禁止**：

- 二次 LLM 判断（用另一个 LLM 调用判断评分是否正确）
- meta-judge 链式评测（评测的评测的评测）
- 归因时调用额外 LLM

归因必须在**同一 evaluation pass** 中完成。

---

# 十一、系统目标总结

本评测系统设计目标：

1. **最大化跨模型一致性**：不同 LLM 执行本评测时，对同一份纪要的评分偏差最小化
2. **最小化语义解释空间**：能用规则检查的不用 LLM Judge，能用原文比对的不用语义推断
3. **消除「感觉评分」**：每条扣分必须引用原文证据 + 维度锚定标准
4. **输出可分析错误来源信号**：通过 error_attribution 区分 model / rubric / ambiguous
5. **支持 Prompt 优化闭环**：评测结果 → 归因分析 → 定位是 Prompt 1 问题还是评测规则问题 → 定向修改 → 复评验证

**一句话定义**：

> This is a deterministic evaluation system with built-in error attribution, not a semantic interpretation model.

---

# 十二、版本记录

| 版本 | 日期 | 变更内容 |
|------|------|---------|
| V1.0 | 2026-06-08 | 初始版本，5 维度评测框架定义 |
| V1.1 | 2026-06-08 | 增加双重扣分禁止机制 + Root Cause Principle |
| V1.2 | 2026-06-08 | 增加 Consistency vs Accuracy 强分离规则 |
| V1.3 | 2026-06-08 | 增加错误归因系统（三分类 + 优先级） |
| V1.4 | 2026-06-08 | **定稿修订**：P0-① omission 从 factual_accuracy 移至 topic_coverage；P0-② 5 维度各补充 5/3/1 评分锚定标准；P0-③ structural 改为"起点5+降级"模式 + ceiling_applied 字段；P1-④ 增加归因偏见矫正规则（举证义务反转为默认 model）；P1-⑤ owner 规则增加双重用途说明；P2-⑥ 2.1 节与第六节去重（改为引用）；P2-⑦ Schema 从空对象补全为完整示例 + 字段约束表；P2-⑧ topic_coverage 补充"已覆盖"精确判定标准 |
| V1.5 | 2026-06-09 | **Mode B 适配**：P0-① 增加 extraction_mode 感知规则（核心原则第6条）；P0-② topic_coverage 增加 Mode B 评分锚定（基于 discussion_points 覆盖度）；P0-③ factual_accuracy 增加 Mode B 适配（检查 discussion_points + key_quotes 准确性）；P0-④ actionability + consistency 增加 Mode B 自动满分规则；P1-⑤ structural_integrity 增加 Mode B 特有结构检查（discussion_points 非空等） |
