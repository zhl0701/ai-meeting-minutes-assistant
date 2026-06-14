"""Update generated_json in all 8 eval dataset files with workflow output."""
import json
import re
import os

DATASET_DIR = r"d:\AI会议纪要助手\P2-AI产品设计\eval\dataset"

# Results extracted from workflow output
# For S001, S003, S007: wrapped in ```json blocks with surrounding text
# For others: raw JSON strings
RESULTS = {}

# --- S001 ---
RESULTS["S001"] = r"""{
  "extraction_mode": "decision_driven",
  "mode_basis": "全文出现≥2次决策关键词，多条明确任务分配",
  "metadata": {
    "title": "产品周例会",
    "datetime": "2024-03-15 10:00-10:25",
    "location": null,
    "participants": ["张薇", "李航", "王磊", "陈晨"],
    "host": null,
    "meeting_type": "周会",
    "extracted_speakers": ["张薇", "李航", "王磊", "陈晨"],
    "missing_fields": ["location", "host"]
  },
  "summary": "产品周例会围绕v2.3版本功能排期确定了导出功能分阶段交付、验证码重试优化及组件库升级评估等关键决策，核心目标是确保客户月底交付节点。",
  "topics": [
    {
      "topic_id": "T1",
      "topic_name": "Excel导出功能",
      "importance": "核心",
      "time_range": null,
      "discussion_summary": "客户催月底上线，否则可能延期付款。张薇起初误记需求为PDF，经核对聊天记录后确认，需求为Excel且需支持自定义字段筛选。",
      "decisions": [
        {
          "content": "先做固定字段版本，v2.3上线",
          "confidence": "高",
          "confidence_basis": "原文有明确决策词'提议'和'同意'，责任人明确",
          "original_quote": "李航提议先做固定字段版本，v2.3上线 ｜ 张薇同意并决策 ｜ 置信度：高",
          "quote_truncated": false
        },
        {
          "content": "自定义字段筛选延至v2.4，由张薇与客户沟通",
          "confidence": "中",
          "confidence_basis": "待客户确认，置信度原文标注为中",
          "original_quote": "自定义字段筛选延至v2.4，由张薇与客户沟通 ｜ 张薇 ｜ 置信度：中（待客户确认）",
          "quote_truncated": false
        }
      ],
      "action_items": [
        {
          "task": "前端报表页面对接接口",
          "owner": "李航",
          "owner_note": null,
          "deadline": "待补充",
          "original_text": "前端报表页面（已ready）对接接口 ｜ 李航"
        },
        {
          "task": "底层表结构改造（自定义字段）",
          "owner": "王磊",
          "owner_note": null,
          "deadline": "v2.4排期",
          "original_text": "底层表结构改造（自定义字段）｜ 王磊 ｜ v2.4排期，评估3-4天"
        }
      ],
      "risks": [
        {
          "description": "自定义字段需改动底层表结构，王磊评估需3-4天，时间窗口紧张",
          "tag": "风险",
          "has_disagreement": false,
          "original_text": "自定义字段需改动底层表结构，王磊评估需3-4天，时间窗口紧张"
        }
      ]
    },
    {
      "topic_id": "T2",
      "topic_name": "登录页验证码问题",
      "importance": "待关注",
      "time_range": null,
      "discussion_summary": "测试反馈偶尔刷不出，第三方服务偶发超时；王磊已加重试机制但未完全解决。",
      "decisions": [
        {
          "content": "增加重试次数（现有基础上+1），暂不换服务商",
          "confidence": "高",
          "confidence_basis": "原文有明确决策词'先这样吧'，责任人明确",
          "original_quote": "增加重试次数（现有基础上+1），暂不换服务商 ｜ 张薇 ｜ 置信度：高",
          "quote_truncated": false
        }
      ],
      "action_items": [
        {
          "task": "调整重试机制",
          "owner": "王磊",
          "owner_note": null,
          "deadline": "尽快",
          "original_text": "调整重试机制 ｜ 王磊 ｜ 尽快"
        }
      ],
      "risks": [
        {
          "description": "换服务商来不及，重试非百分百解决，可能复现",
          "tag": "风险",
          "has_disagreement": false,
          "original_text": "换服务商来不及，重试非百分百解决，可能复现"
        }
      ]
    },
    {
      "topic_id": "T3",
      "topic_name": "组件库升级",
      "importance": "非核心",
      "time_range": null,
      "discussion_summary": "组件库版本老旧，API变更，后续维护成本递增。",
      "decisions": [
        {
          "content": "若评估一天能完成，v2.3同步升级",
          "confidence": "高",
          "confidence_basis": "原文有明确决策词'行'，责任人明确",
          "original_quote": "若评估一天能完成，v2.3同步升级 ｜ 张薇 ｜ 置信度：高（待李航确认后最终定）",
          "quote_truncated": false
        }
      ],
      "action_items": [
        {
          "task": "评估升级工作量及风险",
          "owner": "李航",
          "owner_note": null,
          "deadline": "会后",
          "original_text": "评估升级工作量及风险 ｜ 李航 ｜ 会后"
        }
      ],
      "risks": []
    },
    {
      "topic_id": "T4",
      "topic_name": "UI按钮样式",
      "importance": "非核心",
      "time_range": null,
      "discussion_summary": "按钮改为圆角，陈晨认为颜色偏深与整体风格不搭。",
      "decisions": [
        {
          "content": "颜色调整暂不处理，先跑通功能",
          "confidence": "高",
          "confidence_basis": "原文有明确决策词'回头再说'",
          "original_quote": "颜色回头再说吧，先把功能跑通",
          "quote_truncated": false
        }
      ],
      "action_items": [],
      "risks": []
    }
  ],
  "timeline": [
    {"time": null, "speaker": "张薇", "content": "会议开始，讨论v2.3版本功能排期", "event_type": "话题转换", "topic_id": "T1"},
    {"time": null, "speaker": "李航", "content": "提议先做固定字段版本，v2.3上线", "event_type": "决策节点", "topic_id": "T1"},
    {"time": null, "speaker": "张薇", "content": "同意并决策，自定义字段延至v2.4", "event_type": "决策节点", "topic_id": "T1"},
    {"time": null, "speaker": "王磊", "content": "评估底层表结构改造需3-4天", "event_type": "风险节点", "topic_id": "T1"},
    {"time": null, "speaker": "张薇", "content": "提出登录页验证码刷不出来问题", "event_type": "话题转换", "topic_id": "T2"},
    {"time": null, "speaker": "张薇", "content": "决策增加重试次数，暂不换服务商", "event_type": "决策节点", "topic_id": "T2"},
    {"time": null, "speaker": "李航", "content": "提出组件库版本过老希望升级", "event_type": "话题转换", "topic_id": "T3"},
    {"time": null, "speaker": "张薇", "content": "指示若评估一天能完成则v2.3同步升级", "event_type": "决策节点", "topic_id": "T3"},
    {"time": null, "speaker": "陈晨", "content": "提出按钮颜色与整体风格不搭", "event_type": "话题转换", "topic_id": "T4"},
    {"time": null, "speaker": "张薇", "content": "指示颜色回头再说，先跑通功能", "event_type": "决策节点", "topic_id": "T4"}
  ]
}"""

# --- S002 ---
RESULTS["S002"] = r"""{"extraction_mode":"decision_driven","mode_basis":"全文有≥2个决策关键词，且有多条含责任人任务","metadata":{"title":"技术突发问题排查","datetime":"2024-04-02 14:30-14:55","location":null,"participants":["赵敏","刘洋","孙凯","周婷"],"host":null,"meeting_type":null,"extracted_speakers":["赵敏","刘洋","孙凯","周婷"],"missing_fields":["location","meeting_type"]},"summary":"生产环境用户查询接口间歇性超时紧急排查会，定位根因为数据归档任务全表扫描导致连接池耗尽，确定停任务、扩连接池、分批加索引三步方案。","topics":[{"topic_id":"T1","topic_name":"核心API超时问题排查","importance":"核心","time_range":null,"discussion_summary":"下午13:30起用户查询接口每10分钟一波超时，持续2-3分钟后自愈；日志显示数据库连接池满（峰值50/50）。初步根因为孙凯上周加的每日14:00数据归档任务，对用户表（约200万+条记录）全表扫描且未加索引，占满连接不释放。","decisions":[{"content":"立即停掉数据归档定时任务","confidence":"高","confidence_basis":"原文有明确决策词且已执行","original_quote":"立即停掉数据归档定时任务 ｜ 赵敏 ｜ 置信度：高（已执行）","quote_truncated":false},{"content":"连接池临时由50调至100","confidence":"高","confidence_basis":"原文有明确决策词且为过渡方案","original_quote":"连接池临时由50调至100 ｜ 赵敏 ｜ 置信度：高（过渡方案）","quote_truncated":false}],"action_items":[{"task":"继续监控10分钟，确认超时是否停止","owner":"刘洋","owner_note":null,"deadline":"会中及会后","original_text":"继续监控10分钟，确认超时是否停止 ｜ 刘洋 ｜ 会中及会后"},{"task":"数据归档任务改造：分批处理（500-1000条/批）+ 加索引","owner":"孙凯","owner_note":null,"deadline":"当天下午","original_text":"数据归档任务改造：分批处理（500-1000条/批）+ 加索引 ｜ 孙凯 ｜ 当天下午"},{"task":"如超时复现，立即上报赵敏","owner":"刘洋","owner_note":null,"deadline":"待补充","original_text":"如超时复现，立即上报赵敏 ｜ 刘洋"}],"risks":[{"description":"连接池扩容非长久之计，原文未明确长期风险后果","tag":"风险","has_disagreement":false,"original_text":"连接池扩容非长久之计，原文未明确长期风险后果"},{"description":"根因尚未最终确认（赵敏原话'应该就是这个原因'），存在误判可能","tag":"待确认","has_disagreement":false,"original_text":"根因尚未最终确认（赵敏原话'应该就是这个原因'），存在误判可能"}]}],"timeline":[{"time":null,"speaker":"赵敏","content":"会议开始，讨论生产环境接口间歇性超时","event_type":"话题转换","topic_id":"T1"},{"time":null,"speaker":"孙凯","content":"初步定位根因为数据归档任务全表扫描","event_type":"风险节点","topic_id":"T1"},{"time":null,"speaker":"赵敏","content":"决策立即停掉数据归档定时任务","event_type":"决策节点","topic_id":"T1"},{"time":null,"speaker":"赵敏","content":"决策连接池临时由50调至100","event_type":"决策节点","topic_id":"T1"},{"time":null,"speaker":"刘洋","content":"继续监控10分钟确认超时是否停止","event_type":"行动项节点","topic_id":"T1"},{"time":null,"speaker":"孙凯","content":"数据归档任务需改造为分批处理+加索引","event_type":"行动项节点","topic_id":"T1"}]}"""

# --- S003 ---
RESULTS["S003"] = r"""{"extraction_mode":"decision_driven","mode_basis":"全文含3条明确决策关键词","metadata":{"title":"运营活动复盘","datetime":"2024年5月20日 16:00-16:20","location":null,"participants":["吴芳","郑杰","黄丽"],"host":null,"meeting_type":null,"extracted_speakers":["吴芳","郑杰","黄丽"],"missing_fields":["location","host","meeting_type"]},"summary":"运营团队复盘520促销活动数据，拉新约3200人但转化率较618下降3个百分点，落地页跳出率65%需A/B测试，活动规则文案需法务前置审核，并安排618前召开专项会议跟进问题改进。","topics":[{"topic_id":"T1","topic_name":"活动数据复盘","importance":"核心","time_range":null,"discussion_summary":"投放预算增加20%，但效果不及预期。拉新约3200人，转化率12%（较上次618下降约3个百分点），点击成本上涨（同行抢流量），落地页跳出率65%。","decisions":[{"content":"618前专项会议过此次会议提到的所有问题","confidence":"高","confidence_basis":"吴芳决策","original_quote":"618前专项会议过此次会议提到的所有问题 ｜ 吴芳 ｜ 置信度：高","quote_truncated":false}],"action_items":[],"risks":[]},{"topic_id":"T2","topic_name":"落地页问题分析","importance":"待关注","time_range":null,"discussion_summary":"加载速度平均1.2秒，黄丽判断首屏内容不够吸引人。","decisions":[{"content":"下次活动前针对首屏内容做A/B测试","confidence":"高","confidence_basis":"吴芳决策","original_quote":"下次活动前针对首屏内容做A/B测试 ｜ 吴芳 ｜ 置信度：高","quote_truncated":false}],"action_items":[],"risks":[]},{"topic_id":"T3","topic_name":"活动规则文案","importance":"非核心","time_range":null,"discussion_summary":"活动规则文案被用户投诉看不懂，尤其是满减叠加的逻辑。","decisions":[{"content":"以后活动文案让法务先审","confidence":"高","confidence_basis":"吴芳决策","original_quote":"以后活动文案让法务先审 ｜ 吴芳 ｜ 置信度：高","quote_truncated":false}],"action_items":[],"risks":[]}],"timeline":[{"time":null,"speaker":"吴芳","content":"会议开始，520促销活动数据复盘","event_type":"话题转换","topic_id":"T1"},{"time":null,"speaker":"黄丽","content":"汇报活动数据：拉新约3200人，转化率12%","event_type":"非正式讨论","topic_id":"T1"},{"time":null,"speaker":"吴芳","content":"决策618前专项会议过所有问题","event_type":"决策节点","topic_id":"T1"},{"time":null,"speaker":"黄丽","content":"判断落地页首屏内容不够吸引人","event_type":"非正式讨论","topic_id":"T2"},{"time":null,"speaker":"吴芳","content":"决策下次活动前针对首屏内容做A/B测试","event_type":"决策节点","topic_id":"T2"},{"time":null,"speaker":"吴芳","content":"决策以后活动文案让法务先审","event_type":"决策节点","topic_id":"T3"}]}"""

# --- S004 ---
RESULTS["S004"] = r"""{"extraction_mode":"decision_driven","mode_basis":"全文≥10处明确决策关键词+多条人名+动作+时间任务分配","metadata":{"title":"季度产品规划会","datetime":"2024-01-08 09:30-12:00","location":null,"participants":["孙明","林佳","张伟","王芳","赵强","陈涛","刘洋"],"host":null,"meeting_type":null,"extracted_speakers":["孙明","林佳","张伟","王芳","赵强","陈涛","刘洋"],"missing_fields":["location","host","meeting_type"]},"summary":"Q1产品规划会因有效人力仅七成收缩范围：B端字段级权限必做，C端只做核心链路，中台推迟Q2；运营看板前端做简单版；ERP两周内可接；C端UI分三期替换；争取涨薪留核心后端。","topics":[{"topic_id":"T1","topic_name":"Q1整体方向与资源评估","importance":"核心","time_range":null,"discussion_summary":"技术Q1两核心后端要离职，新人到岗至少一个月，有效人力约七成。决定收缩三方向范围，B端必做（合同承诺），C端只做核心链路，中台推迟Q2。","decisions":[{"content":"三方向范围收缩：B端必做（合同承诺），C端只做核心链路，中台推迟Q2","confidence":"高","confidence_basis":"林佳提议，孙明及与会人采纳，置信度明确为高","original_quote":"三方向范围收缩：B端必做（合同承诺），C端只做核心链路，中台推迟Q2","quote_truncated":false},{"content":"赵强与HR推进涨薪留住一个核心后端","confidence":"高","confidence_basis":"孙明指示，置信度明确为高","original_quote":"赵强与HR推进涨薪留住一个核心后端","quote_truncated":false}],"action_items":[{"task":"HR推进离职交接及新人到岗","owner":"赵强/HR","owner_note":null,"deadline":"尽快","original_text":"HR推进离职交接及新人到岗｜赵强/HR｜尽快"},{"task":"孙明亲自跟进HR挽留与招聘进度","owner":"孙明","owner_note":null,"deadline":"会后","original_text":"孙明亲自跟进HR挽留与招聘进度｜孙明｜会后"}],"risks":[{"description":"离职交接与新人按时到岗是里程碑前提条件，未明确若未满足的后果","tag":"风险","has_disagreement":false,"original_text":"赵强强调离职交接与新人按时到岗是里程碑前提条件，原文未明确若未满足的后果"},{"description":"离职人员最终去留及到岗时间未确定","tag":"待确认","has_disagreement":false,"original_text":"遗留待确认：离职人员最终去留及到岗时间"}]},{"topic_id":"T2","topic_name":"B端字段级权限管理","importance":"核心","time_range":null,"discussion_summary":"大客户要求字段级权限控制，当前架构需底层改造。决定由架构组出缓存方案，按1月底PRD→2月开发→3月中提测→3月底上线推进。","decisions":[{"content":"架构组出缓存方案解决字段级权限性能问题","confidence":"高","confidence_basis":"赵强决策，附带一周内时间要求","original_quote":"架构组出缓存方案（粒度设计）","quote_truncated":false}],"action_items":[{"task":"出权限管理PRD","owner":"张伟","owner_note":null,"deadline":"1月底","original_text":"出权限管理PRD｜张伟｜1月底"}],"risks":[]},{"topic_id":"T3","topic_name":"C端体验优化","importance":"核心","time_range":null,"discussion_summary":"App冷启动超3秒，推荐算法点击率4%低于行业6%。冷启动确定采用模块懒加载；推荐算法因算法团队Q1排满，优先级后移。","decisions":[{"content":"冷启动优化采用模块懒加载方案","confidence":"高","confidence_basis":"方案已确定为模块懒加载","original_quote":"方案：模块懒加载（初始化加载过多）","quote_truncated":false},{"content":"孙明私下与算法负责人沟通推荐模型需求能否插入，优先级往后排","confidence":"低","confidence_basis":"待反馈，结果不确定","original_quote":"孙明私下与算法负责人沟通能否插入；优先级往后排一点","quote_truncated":false}],"action_items":[],"risks":[{"description":"算法团队Q1排满，推荐模型优化可能无法排入","tag":"待确认","has_disagreement":false,"original_text":"遗留待确认：算法团队能否支持推荐模型Q1插入"}]},{"topic_id":"T4","topic_name":"运营数据看板","importance":"非核心","time_range":null,"discussion_summary":"运营团队需统一数据看板，当前数据分散需手动导出。决定由前端抽一人先做简单版，不等中台，2月底出第一版。","decisions":[{"content":"数据看板若不复杂则由前端抽一人先做简单版，不等中台","confidence":"高","confidence_basis":"孙明直接决策，置信度明确为高","original_quote":"数据看板改动如果不算复杂就不用等中台，前端抽一人先做简单版","quote_truncated":false}],"action_items":[{"task":"前端工作量评估","owner":"赵强","owner_note":null,"deadline":"会后","original_text":"前端工作量评估｜赵强｜会后"}],"risks":[]},{"topic_id":"T5","topic_name":"大客户ERP对接","importance":"待关注","time_range":null,"discussion_summary":"标杆客户提出ERP对接需求，项目金额可观。决定若技术评估不超过两周则安排，接口需按公司标准，不破坏现有架构。","decisions":[{"content":"技术评估工作量若不超过两周可接，接口设计按公司标准","confidence":"高","confidence_basis":"孙明给出明确条件边界，待评估结果","original_quote":"技术评估工作量，若不超过两周可接，并且接口设计按公司标准","quote_truncated":false}],"action_items":[{"task":"工作量评估","owner":"张伟/技术","owner_note":null,"deadline":"会后","original_text":"工作量评估｜张伟/技术｜会后"}],"risks":[{"description":"ERP对接工作量评估结果待确认，是否两周内完成未知","tag":"待确认","has_disagreement":false,"original_text":"遗留待确认：ERP对接工作量评估结果"}]},{"topic_id":"T6","topic_name":"里程碑对齐","importance":"非核心","time_range":null,"discussion_summary":"对齐Q1关键节点：1月底权限管理PRD，2月同步开发权限看板及C端优化，3月中提测，3月底上线。","decisions":[],"action_items":[{"task":"各负责人整理详细计划","owner":"全体","owner_note":"角色名，需会后手动补充具体人名","deadline":"周五前发出","original_text":"各负责人整理详细计划｜全体｜周五前发出"}],"risks":[]},{"topic_id":"T7","topic_name":"C端UI改版","importance":"非核心","time_range":null,"discussion_summary":"设计负责人希望更换设计规范，全面更换工作量大。决定分期执行：先改核心页面（首页、个人中心），其余逐步替换，约三个迭代完成。","decisions":[{"content":"先改核心页面（首页、个人中心），其余逐步替换，约三个迭代","confidence":"高","confidence_basis":"孙明同意，置信度明确为高","original_quote":"先改核心页面（首页、个人中心），其余逐步替换，约三个迭代","quote_truncated":false}],"action_items":[],"risks":[]}],"timeline":[{"time":null,"speaker":"林佳","content":"提出Q1三大方向——B端权限管理、C端优化、中台建设","event_type":"话题转换","topic_id":"T1"},{"time":null,"speaker":"赵强","content":"报告两名核心后端要离职，有效人力仅七成","event_type":"风险节点","topic_id":"T1"},{"time":null,"speaker":"林佳","content":"提议收缩三方向范围，中台推迟Q2","event_type":"决策节点","topic_id":"T1"},{"time":null,"speaker":"孙明","content":"指示赵强与HR推进涨薪留住一个核心后端","event_type":"决策节点","topic_id":"T1"},{"time":null,"speaker":"张伟","content":"汇报B端字段级权限管理评估，需一个多月","event_type":"非正式讨论","topic_id":"T2"},{"time":null,"speaker":"赵强","content":"决策架构组出缓存方案解决性能问题","event_type":"决策节点","topic_id":"T2"},{"time":null,"speaker":"王芳","content":"汇报C端冷启动及推荐算法现状","event_type":"非正式讨论","topic_id":"T3"},{"time":null,"speaker":"孙明","content":"决策推荐算法优先级后移，私下与算法负责人沟通","event_type":"决策节点","topic_id":"T3"},{"time":null,"speaker":"刘洋","content":"提出运营数据看板需求，数据分散需手动导出","event_type":"话题转换","topic_id":"T4"},{"time":null,"speaker":"孙明","content":"决策前端抽一人先做简单版看板，2月底出第一版","event_type":"决策节点","topic_id":"T4"},{"time":null,"speaker":"张伟","content":"提出大客户ERP对接需求","event_type":"话题转换","topic_id":"T5"},{"time":null,"speaker":"孙明","content":"决策条件通过——两周以内可做，接口需标准化","event_type":"决策节点","topic_id":"T5"},{"time":null,"speaker":"陈涛","content":"提出C端UI改版设计规范更换需求","event_type":"话题转换","topic_id":"T7"},{"time":null,"speaker":"孙明","content":"决策先改核心页面，分期逐步替换","event_type":"决策节点","topic_id":"T7"}]}"""

# --- S005 ---
RESULTS["S005"] = r"""{"extraction_mode":"decision_driven","mode_basis":"大量明确技术决策和任务分配","metadata":{"title":"技术架构评审会","datetime":"2024年6月12日 14:00-16:30","location":null,"participants":["赵强","钱峰","孙凯","李娜","周伟","吴敏"],"host":null,"meeting_type":null,"extracted_speakers":["赵强","钱峰","孙凯","李娜","周伟","吴敏"],"missing_fields":["location","host","meeting_type"]},"summary":"技术架构评审会评审微服务拆分方案，决定Q3按业务域拆分用户/订单/支付中心，采用Spring Cloud Gateway网关、Sentinel熔断、K8s部署，服务间启用mTLS安全通信。","topics":[{"topic_id":"T1","topic_name":"拆分策略与优先级","importance":"核心","time_range":null,"discussion_summary":"单体应用庞大部署慢，按业务域拆分，Q3先拆用户中心、订单中心、支付中心，消息服务可靠性要求高放Q4第二阶段，Token机制沿用JWT由用户中心签发。","decisions":[{"content":"按业务域切分，Q3先拆用户中心、订单中心、支付中心","confidence":"高","confidence_basis":"钱峰方案、赵强确认","original_quote":"按业务域切分，Q3先拆用户中心、订单中心、支付中心｜钱峰方案、赵强确认｜置信度：高","quote_truncated":false},{"content":"消息服务Q4第二阶段（可靠性要求高，先保核心链路）","confidence":"高","confidence_basis":"钱峰提出，无反对意见","original_quote":"消息服务Q4第二阶段（可靠性要求高，先保核心链路）｜钱峰｜置信度：高","quote_truncated":false},{"content":"Token机制不变，JWT由用户中心签发，其他服务验签","confidence":"高","confidence_basis":"钱峰方案","original_quote":"Token机制不变，JWT由用户中心签发，其他服务验签｜钱峰｜置信度：高","quote_truncated":false}],"action_items":[{"task":"方案按讨论修改，周四再review","owner":"钱峰","owner_note":null,"deadline":"周四前","original_text":"方案按讨论修改，周四再review｜钱峰｜周四前"}],"risks":[{"description":"用户中心拆时登录态兼容需改造（Session→无状态）","tag":"风险","has_disagreement":false,"original_text":"用户中心拆时登录态兼容需改造（Session→无状态）"}]},{"topic_id":"T2","topic_name":"API Gateway选型","importance":"核心","time_range":null,"discussion_summary":"Kong功能全但学习成本高，Spring Cloud Gateway贴合技术栈，最终选定Spring Cloud Gateway。","decisions":[{"content":"采用Spring Cloud Gateway（团队熟悉、易排查）","confidence":"高","confidence_basis":"孙凯提议、赵强确认","original_quote":"采用Spring Cloud Gateway（团队熟悉、易排查）｜孙凯提议、赵强确认｜置信度：高","quote_truncated":false}],"action_items":[],"risks":[]},{"topic_id":"T3","topic_name":"数据层拆分","importance":"核心","time_range":null,"discussion_summary":"先同数据库实例schema级隔离实现代码解耦，物理拆库延后第二阶段，周伟指出同实例资源竞争仍存在，缓解措施为读写分离。","decisions":[{"content":"先schema隔离实现代码解耦，物理拆库延后","confidence":"高","confidence_basis":"钱峰方案","original_quote":"先schema隔离实现代码解耦，物理拆库延后｜钱峰｜置信度：高","quote_truncated":false}],"action_items":[],"risks":[{"description":"单实例CPU打满仍会影响多服务（原文未明确缓解措施）","tag":"风险","has_disagreement":false,"original_text":"单实例CPU打满仍会影响多服务（原文未明确缓解措施）"}]},{"topic_id":"T4","topic_name":"服务间安全","importance":"核心","time_range":null,"discussion_summary":"内部调用裸调无认证，决定服务间走内部网络加mTLS，证书配自动续期，敏感操作保留审计日志。","decisions":[{"content":"服务间走内部网络+mTLS","confidence":"高","confidence_basis":"钱峰方案","original_quote":"服务间走内部网络+mTLS｜钱峰｜置信度：高","quote_truncated":false},{"content":"证书自动续期","confidence":"高","confidence_basis":"钱峰方案","original_quote":"证书自动续期｜钱峰｜置信度：高","quote_truncated":false},{"content":"敏感操作保留审计日志","confidence":"高","confidence_basis":"回应吴敏顾虑","original_quote":"敏感操作保留审计日志｜钱峰（回应吴敏顾虑）｜置信度：高","quote_truncated":false}],"action_items":[],"risks":[]},{"topic_id":"T5","topic_name":"前端改造与跨域","importance":"核心","time_range":null,"discussion_summary":"前端只感知一个域名，Gateway做服务路由，前端调用统一走Gateway。","decisions":[{"content":"前端调用统一走Gateway","confidence":"高","confidence_basis":"钱峰方案","original_quote":"前端调用统一走Gateway｜钱峰｜置信度：高","quote_truncated":false}],"action_items":[],"risks":[]},{"topic_id":"T6","topic_name":"熔断与降级","importance":"核心","time_range":null,"discussion_summary":"Gateway层需做熔断降级避免服务挂掉返回500错误，候选Hystrix vs Sentinel，最终采用Sentinel。","decisions":[{"content":"采用Sentinel（阿里开源，文档全、功能强）","confidence":"高","confidence_basis":"钱峰方案","original_quote":"采用Sentinel（阿里开源，文档全、功能强）｜钱峰｜置信度：高","quote_truncated":false}],"action_items":[],"risks":[]},{"topic_id":"T7","topic_name":"部署与监控","importance":"核心","time_range":null,"discussion_summary":"Kubernetes模板部署支持水平扩容，CI/CD按服务独立构建发布目标不超10分钟，监控Prometheus+Grafana，链路追踪SkyWalking。","decisions":[],"action_items":[{"task":"部署模板及流水线改造","owner":"周伟","owner_note":null,"deadline":"待补充","original_text":"部署模板及流水线改造｜周伟"}],"risks":[]}],"timeline":[{"time":null,"speaker":"赵强","content":"会议开始，微服务拆分方案评审","event_type":"话题转换","topic_id":"T1"},{"time":null,"speaker":"钱峰","content":"提出按业务域切分，Q3先拆用户/订单/支付中心","event_type":"决策节点","topic_id":"T1"},{"time":null,"speaker":"孙凯","content":"提议采用Spring Cloud Gateway","event_type":"决策节点","topic_id":"T2"},{"time":null,"speaker":"周伟","content":"指出同实例资源竞争仍存在","event_type":"风险节点","topic_id":"T3"},{"time":null,"speaker":"钱峰","content":"决策先schema隔离，物理拆库延后","event_type":"决策节点","topic_id":"T3"},{"time":null,"speaker":"吴敏","content":"提出服务间安全顾虑","event_type":"风险节点","topic_id":"T4"},{"time":null,"speaker":"钱峰","content":"决策服务间走mTLS+证书自动续期+审计日志","event_type":"决策节点","topic_id":"T4"},{"time":null,"speaker":"钱峰","content":"决策前端调用统一走Gateway","event_type":"决策节点","topic_id":"T5"},{"time":null,"speaker":"钱峰","content":"决策采用Sentinel做熔断降级","event_type":"决策节点","topic_id":"T6"},{"time":null,"speaker":"周伟","content":"汇报部署与监控方案","event_type":"行动项节点","topic_id":"T7"}]}"""

# --- S006 ---
RESULTS["S006"] = r"""{"extraction_mode":"decision_driven","mode_basis":"大量决策关键词，明确含时间任务分配","metadata":{"title":"跨部门项目启动会（星辰计划）","datetime":"2024年7月18日 10:00-12:15","location":null,"participants":["陈总","孙明","赵强","郑华","李婷","王芳","林佳","吴敏"],"host":null,"meeting_type":"项目启动","extracted_speakers":["陈总","孙明","赵强","郑华","李婷","王芳","林佳","吴敏"],"missing_fields":["location","host"]},"summary":"大客户'星辰计划'供应链定制项目启动会，金额八位数、四个月工期。需求文档存在延期风险明确红线，SAP对接通过RFC+OData，可配置工作流先做MVP，等保三级需整改，组建8人虚拟团队。","topics":[{"topic_id":"T1","topic_name":"项目背景与目标","importance":"非核心","time_range":null,"discussion_summary":"客户XX集团，行业头部，项目金额八位数。目标深度定制供应链管理系统（工作流引擎、多组织架构、SAP对接）。战略价值为标杆客户可复制。IT总监看重稳定性验收严格。","decisions":[],"action_items":[],"risks":[]},{"topic_id":"T2","topic_name":"工期与需求风险","importance":"核心","time_range":null,"discussion_summary":"合同工期4个月（9月1日启动12月底交付）。客户需求文档8月底给但可能延期（内部流程长审批多）。陈总设定需求不定稿不开工红线。","decisions":[{"content":"需求不定稿不开工（红线）","confidence":"高","confidence_basis":"陈总明确决策标注为红线","original_quote":"需求不定稿不开工（红线）｜陈总｜置信度：高","quote_truncated":false},{"content":"郑华下周再拜访催需求","confidence":"中","confidence_basis":"客户内部流程长","original_quote":"郑华下周再拜访催需求｜郑华｜置信度：中（客户内部流程长）","quote_truncated":false}],"action_items":[{"task":"继续催需求文档","owner":"郑华","owner_note":null,"deadline":"下周拜访","original_text":"继续催需求文档｜郑华｜下周拜访"}],"risks":[{"description":"客户需求文档8月底给，可能延期","tag":"风险","has_disagreement":false,"original_text":"风险：客户需求文档8月底给，可能延期（客户内部流程长、审批层级多）"}]},{"topic_id":"T3","topic_name":"工作流引擎方案","importance":"核心","time_range":null,"discussion_summary":"客户三事业部流程各异。方案为可配置工作流引入开源引擎（Flowable/Camunda）。MVP先用下拉选择配置简化方式。","decisions":[{"content":"MVP先用下拉选择配置，拖拽设计器后续优化","confidence":"高","confidence_basis":"陈总明确拍板决策","original_quote":"MVP先用下拉选择配置，拖拽设计器后续优化｜陈总｜置信度：高","quote_truncated":false}],"action_items":[],"risks":[{"description":"Flowable二次开发学习曲线陡","tag":"风险","has_disagreement":false,"original_text":"Flowable二次开发学习曲线陡"}]},{"topic_id":"T4","topic_name":"SAP对接","importance":"核心","time_range":null,"discussion_summary":"系统SAP S/4HANA，通过RFC（读数据）+OData（写数据）对接。核心字段约50个。客户SAP顾问协助翻译德文接口文档。","decisions":[{"content":"核心字段50个先对接，其余延后","confidence":"高","confidence_basis":"赵强/李婷确认","original_quote":"核心字段50个先对接，其余延后｜赵强/李婷确认｜置信度：高","quote_truncated":false}],"action_items":[],"risks":[]},{"topic_id":"T5","topic_name":"团队配置与合同","importance":"核心","time_range":null,"discussion_summary":"虚拟项目组8人（产品1、前端2、后端3、测试1、运维1），林佳兼任项目经理。毛利率约35%，变更多则下降。","decisions":[{"content":"合同变更控制：超10%变更额外收费","confidence":"高","confidence_basis":"陈总决策","original_quote":"合同变更控制：超10%变更额外收费｜陈总｜置信度：高","quote_truncated":false},{"content":"法务把关合同条款","confidence":"高","confidence_basis":"陈总决策","original_quote":"法务把关合同条款｜陈总｜置信度：高","quote_truncated":false}],"action_items":[],"risks":[]},{"topic_id":"T6","topic_name":"安全合规","importance":"核心","time_range":null,"discussion_summary":"客户要求等保三级认证，当前系统仅等保二级。整改项：日志审计、访问控制、数据加密。预计两到三周。","decisions":[{"content":"安全整改尽早启动，预计2-3周","confidence":"高","confidence_basis":"吴敏评估，陈总指示尽早启动","original_quote":"安全整改尽早启动，预计2-3周｜吴敏｜置信度：高","quote_truncated":false}],"action_items":[{"task":"整改清单执行","owner":"吴敏","owner_note":null,"deadline":"陈总指示尽早启动","original_text":"整改清单执行｜吴敏｜陈总指示尽早启动"}],"risks":[]},{"topic_id":"T7","topic_name":"市场配合","importance":"核心","time_range":null,"discussion_summary":"准备案例包装素材，交付后联合推广。","decisions":[{"content":"准备案例包装素材，交付后联合推广","confidence":"高","confidence_basis":"王芳决策","original_quote":"准备案例包装素材，交付后联合推广｜王芳｜置信度：高","quote_truncated":false}],"action_items":[{"task":"案例模板先准备","owner":"王芳","owner_note":null,"deadline":"待补充","original_text":"案例模板先准备｜王芳"}],"risks":[]},{"topic_id":"T8","topic_name":"总体行动项（陈总结尾指派）","importance":"核心","time_range":null,"discussion_summary":"陈总结尾指派总体行动项：技术预研和项目计划细化。","decisions":[],"action_items":[{"task":"开始技术预研（工作流引擎及SAP对接）","owner":"赵强","owner_note":null,"deadline":"会后","original_text":"开始技术预研（工作流引擎及SAP对接）｜赵强｜会后"},{"task":"细化项目计划","owner":"林佳","owner_note":null,"deadline":"周五前给陈总","original_text":"细化项目计划｜林佳｜周五前给陈总"}],"risks":[]}],"timeline":[{"time":null,"speaker":"陈总","content":"会议开始，星辰计划项目启动","event_type":"话题转换","topic_id":"T1"},{"time":null,"speaker":"郑华","content":"汇报项目背景与客户情况","event_type":"非正式讨论","topic_id":"T1"},{"time":null,"speaker":"陈总","content":"决策需求不定稿不开工（红线）","event_type":"决策节点","topic_id":"T2"},{"time":null,"speaker":"陈总","content":"决策MVP先用下拉选择配置工作流","event_type":"决策节点","topic_id":"T3"},{"time":null,"speaker":"赵强","content":"确认SAP核心字段50个先对接","event_type":"决策节点","topic_id":"T4"},{"time":null,"speaker":"陈总","content":"决策合同变更超10%额外收费","event_type":"决策节点","topic_id":"T5"},{"time":null,"speaker":"吴敏","content":"汇报等保三级整改需2-3周","event_type":"非正式讨论","topic_id":"T6"},{"time":null,"speaker":"陈总","content":"指示安全整改尽早启动","event_type":"决策节点","topic_id":"T6"},{"time":null,"speaker":"王芳","content":"决策准备案例包装素材","event_type":"决策节点","topic_id":"T7"},{"time":null,"speaker":"陈总","content":"指派赵强开始技术预研","event_type":"行动项节点","topic_id":"T8"},{"time":null,"speaker":"陈总","content":"指派林佳周五前细化项目计划","event_type":"行动项节点","topic_id":"T8"}]}"""

# --- S007 ---
RESULTS["S007"] = r"""{"extraction_mode":"decision_driven","mode_basis":"会议含明确决策、行动项与风险要素","metadata":{"title":"月度经营分析会","datetime":"2024年8月5日 09:00-11:30","location":null,"participants":["陈总","王副总","孙明","郑华","刘洋","王芳","赵强","张丽"],"host":null,"meeting_type":null,"extracted_speakers":["陈总","王副总","孙明","郑华","刘洋","王芳","赵强","张丽"],"missing_fields":["location","host","meeting_type"]},"summary":"7月经营分析会：收入环比降12%，两客户流失，市场投放超预算，产品反馈不佳。形成多项决策与行动项涵盖客户评估、技术复盘、功能交付及预算调整等。","topics":[{"topic_id":"T1","topic_name":"财务数据概览","importance":"待关注","time_range":null,"discussion_summary":"7月收入环比下降12%（新签降20%，续费率从85%降至78%），成本平稳，市场投放超预算15%。","decisions":[],"action_items":[],"risks":[{"description":"收入下降12%，新客户减少+老客户续费率下滑双重压力","tag":"风险","has_disagreement":false,"original_text":"收入：环比下降12%。原因1：新客户签约数环比下降20%。原因2：老客户续费率从85%降至78%。"},{"description":"市场投放费用超预算15%","tag":"风险","has_disagreement":false,"original_text":"成本：人力平稳，市场投放超预算15%。"}]},{"topic_id":"T2","topic_name":"客户流失分析","importance":"核心","time_range":null,"discussion_summary":"A公司预算收紧采购决策权收总部，B公司三次工单超时（两次技术故障）不满服务稳定性。","decisions":[{"content":"客户健康度评估，按风险等级分类，高风险提前介入","confidence":"高","confidence_basis":"刘洋牵头","original_quote":"客户健康度评估，按风险等级分类，高风险提前介入","quote_truncated":false}],"action_items":[{"task":"客户健康度方案","owner":"刘洋","owner_note":null,"deadline":"下周","original_text":"下周给方案｜刘洋｜下周"},{"task":"约A公司总部采购负责人见面","owner":"郑华","owner_note":null,"deadline":"下周","original_text":"约A公司总部采购负责人见面｜郑华｜下周"}],"risks":[{"description":"原文未明确评估B公司挽回可能性","tag":"待确认","has_disagreement":false,"original_text":"原文未明确评估B公司挽回可能性"}]},{"topic_id":"T3","topic_name":"市场投放问题","importance":"核心","time_range":null,"discussion_summary":"抖音新渠道CPA比预期高近一倍，后半月已止损。","decisions":[{"content":"抖音预算砍掉，转至SEM","confidence":"高","confidence_basis":"王芳提出决策","original_quote":"抖音预算砍掉，转至SEM｜王芳｜置信度：高","quote_truncated":false},{"content":"新渠道先小规模测试，再扩大投放","confidence":"高","confidence_basis":"陈总指示","original_quote":"新渠道先小规模测试，再扩大投放｜陈总指示｜置信度：高","quote_truncated":false}],"action_items":[{"task":"8月预算调整执行","owner":"王芳","owner_note":null,"deadline":"待补充","original_text":"8月预算调整执行｜王芳"}],"risks":[]},{"topic_id":"T4","topic_name":"产品反馈问题","importance":"核心","time_range":null,"discussion_summary":"v2.5智能推荐结果不精准（算法模型待优化+埋点覆盖不够），自动化报表配置太复杂。","decisions":[{"content":"8月优先安排埋点","confidence":"高","confidence_basis":"赵强明确承诺8月优先排","original_quote":"8月优先安排埋点｜赵强｜置信度：高","quote_truncated":false}],"action_items":[],"risks":[{"description":"推荐算法优化是Q3重点，原文未明确优化周期","tag":"风险","has_disagreement":false,"original_text":"推荐算法优化是Q3重点，原文未明确优化周期"}]},{"topic_id":"T5","topic_name":"回款与销售人力","importance":"核心","time_range":null,"discussion_summary":"一单因多语言功能未按时交付延迟付款。销售7月走两人（被挖+创业）。","decisions":[{"content":"多语言功能8月15日前交付","confidence":"高","confidence_basis":"孙明明确承诺deadline","original_quote":"多语言功能8月15日前交付｜孙明｜置信度：高","quote_truncated":false},{"content":"郑华与客户沟通按原计划付款","confidence":"中","confidence_basis":"待客户确认","original_quote":"郑华与客户沟通按原计划付款｜郑华｜置信度：中（待客户确认）","quote_truncated":false},{"content":"销售招聘张丽亲自盯，同步看内部培养","confidence":"高","confidence_basis":"陈总明确指示","original_quote":"销售招聘张丽亲自盯，同步看内部培养｜陈总｜置信度：高","quote_truncated":false}],"action_items":[{"task":"招聘加速推进","owner":"张丽","owner_note":null,"deadline":"待补充","original_text":"招聘加速推进｜张丽"}],"risks":[]},{"topic_id":"T6","topic_name":"竞争对手降价","importance":"核心","time_range":null,"discussion_summary":"竞争对手低价30%挖客户，部分客户比价。","decisions":[{"content":"不打价格战，整理优势案例及ROI数据讲价值差异","confidence":"高","confidence_basis":"陈总明确拍板","original_quote":"不打价格战，整理优势案例及ROI数据讲价值差异｜陈总｜置信度：高","quote_truncated":false}],"action_items":[{"task":"销售整理优势案例（含ROI）","owner":"郑华","owner_note":null,"deadline":"待补充","original_text":"销售整理优势案例（含ROI）｜郑华"}],"risks":[]},{"topic_id":"T7","topic_name":"技术稳定性复盘","importance":"核心","time_range":null,"discussion_summary":"两次技术故障（数据库主从切换5分钟+CDN节点异常）影响B公司。","decisions":[{"content":"故障复盘报告周三前提交，含根因和预防措施","confidence":"高","confidence_basis":"赵强负责","original_quote":"故障复盘报告周三前提交，含根因和预防措施｜赵强｜周三前","quote_truncated":false}],"action_items":[],"risks":[{"description":"非走过场（原文未明确具体执行标准）","tag":"语气待确认","has_disagreement":false,"original_text":"非走过场（原文未明确具体执行标准）"}]},{"topic_id":"T8","topic_name":"下周进度对齐","importance":"核心","time_range":null,"discussion_summary":"对齐后续进度。","decisions":[{"content":"下周同一时间再对齐进度","confidence":"高","confidence_basis":"陈总提出","original_quote":"下周同一时间再对齐进度｜陈总｜置信度：高","quote_truncated":false}],"action_items":[{"task":"各部门行动计划整理发出","owner":"全体","owner_note":null,"deadline":"明天","original_text":"各部门行动计划｜全体｜明天发出"}],"risks":[]}],"timeline":[{"time":null,"speaker":"陈总","content":"会议开始，7月经营数据分析","event_type":"话题转换","topic_id":"T1"},{"time":null,"speaker":"王副总","content":"汇报财务数据概览","event_type":"非正式讨论","topic_id":"T1"},{"time":null,"speaker":"刘洋","content":"分析客户流失原因","event_type":"风险节点","topic_id":"T2"},{"time":null,"speaker":"刘洋","content":"决策客户健康度评估","event_type":"决策节点","topic_id":"T2"},{"time":null,"speaker":"王芳","content":"汇报抖音CPA过高已止损","event_type":"非正式讨论","topic_id":"T3"},{"time":null,"speaker":"陈总","content":"决策新渠道先小规模测试","event_type":"决策节点","topic_id":"T3"},{"time":null,"speaker":"赵强","content":"汇报v2.5产品反馈问题","event_type":"非正式讨论","topic_id":"T4"},{"time":null,"speaker":"孙明","content":"决策多语言功能8/15前交付","event_type":"决策节点","topic_id":"T5"},{"time":null,"speaker":"陈总","content":"决策不打价格战","event_type":"决策节点","topic_id":"T6"},{"time":null,"speaker":"赵强","content":"被指派提交故障复盘报告","event_type":"行动项节点","topic_id":"T7"},{"time":null,"speaker":"陈总","content":"决策下周同一时间再对齐","event_type":"决策节点","topic_id":"T8"}]}"""

# --- S008 ---
RESULTS["S008"] = r"""{
  "extraction_mode": "decision_driven",
  "mode_basis": "全文大量决策关键词和明确任务分配",
  "metadata": {
    "title": "产品+技术+运营三方协同会",
    "datetime": "2024年9月10日 14:00-17:00",
    "location": null,
    "participants": ["林佳", "张伟", "王芳", "赵强", "孙凯", "李娜", "刘洋", "黄丽", "陈涛"],
    "host": null,
    "meeting_type": null,
    "extracted_speakers": ["林佳", "张伟", "王芳", "赵强", "孙凯", "李娜", "刘洋", "黄丽", "陈涛"],
    "missing_fields": ["location", "host", "meeting_type"]
  },
  "summary": "Q3三方协同会对焦项目进度、资源冲突与协作问题。用户中心迁移延期需临时方案；前端资源重新分配；7日留存率下降，新用户引导提优先级；数据大屏与客户看板合并；确立跨团队协作规范。",
  "topics": [
    {
      "topic_id": "T1",
      "topic_name": "Q3项目进度总览",
      "importance": "非核心",
      "time_range": null,
      "discussion_summary": "并行项目：微服务拆分、性能优化、新版管理后台。整体状态：进度紧张（赵强坦言）。",
      "decisions": [],
      "action_items": [],
      "risks": []
    },
    {
      "topic_id": "T2",
      "topic_name": "微服务拆分——用户中心迁移",
      "importance": "核心",
      "time_range": null,
      "discussion_summary": "比预期慢一周，数据迁移工具不稳定，改分批迁移（每次1万条）。计划由9月底→10月中上线，影响B端交付和C端首页。",
      "decisions": [
        {
          "content": "用户中心临时方案（代码质量差，后期还债）",
          "confidence": "中",
          "confidence_basis": "林佳提议、赵强同意、张伟支持先保证交付",
          "original_quote": "用户中心临时方案（代码质量差，后期还债）｜林佳提议、赵强同意、张伟支持先保证交付｜置信度：中（技术债累积）",
          "quote_truncated": false
        },
        {
          "content": "前端推荐接口做降级（挂时展示默认内容）",
          "confidence": "高",
          "confidence_basis": "李娜方案",
          "original_quote": "前端推荐接口做降级（挂时展示默认内容）｜李娜｜置信度：高",
          "quote_truncated": false
        }
      ],
      "action_items": [
        {
          "task": "评估临时方案工作量",
          "owner": "孙凯",
          "owner_note": null,
          "deadline": "周二给结论",
          "original_text": "评估临时方案工作量｜孙凯｜周二给结论"
        }
      ],
      "risks": [
        {
          "description": "临时方案代码质量较差，后续需还债",
          "tag": "风险",
          "has_disagreement": false,
          "original_text": "临时方案代码质量较差，后续需还债"
        }
      ]
    },
    {
      "topic_id": "T3",
      "topic_name": "前端资源分配",
      "importance": "核心",
      "time_range": null,
      "discussion_summary": "需求：微服务前端改造、管理后台重构、C端首页改版、双十一活动页。前端无资源接活动页，林佳重新排定优先级。",
      "decisions": [
        {
          "content": "活动页抽一人专职做（公司重头戏）",
          "confidence": "高",
          "confidence_basis": "林佳决策",
          "original_quote": "活动页抽一人专职做（公司重头戏）｜林佳｜置信度：高",
          "quote_truncated": false
        },
        {
          "content": "管理后台另一人做（内部效率工具）",
          "confidence": "高",
          "confidence_basis": "林佳决策",
          "original_quote": "管理后台另一人做（内部效率工具）｜林佳｜置信度：高",
          "quote_truncated": false
        },
        {
          "content": "首页改版推迟两周",
          "confidence": "高",
          "confidence_basis": "Q3 OKR可能完不成，林佳向陈总解释",
          "original_quote": "首页改版推迟两周｜林佳｜置信度：高（Q3 OKR可能完不成，林佳向陈总解释）",
          "quote_truncated": false
        }
      ],
      "action_items": [
        {
          "task": "向陈总解释OKR事宜",
          "owner": "林佳",
          "owner_note": null,
          "deadline": "待补充",
          "original_text": "向陈总解释OKR事宜｜林佳"
        }
      ],
      "risks": []
    },
    {
      "topic_id": "T4",
      "topic_name": "用户流失分析",
      "importance": "核心",
      "time_range": null,
      "discussion_summary": "7日留存率从45%降至38%（下降7个百分点），根因：新用户首次使用引导不够，注册后不知道干什么。",
      "decisions": [
        {
          "content": "新用户引导优先级提升，与首页改版一起做",
          "confidence": "高",
          "confidence_basis": "林佳明确决策",
          "original_quote": "新用户引导优先级提升，与首页改版一起做｜林佳｜置信度：高",
          "quote_truncated": false
        }
      ],
      "action_items": [
        {
          "task": "出具用户流失环节详细报告",
          "owner": "黄丽",
          "owner_note": null,
          "deadline": "周三前",
          "original_text": "出具用户流失环节详细报告｜黄丽｜周三前"
        }
      ],
      "risks": [
        {
          "description": "引导流程设计陈涛一直在排期未排上，需强制插入",
          "tag": "风险",
          "has_disagreement": false,
          "original_text": "引导流程设计陈涛一直在排期未排上，需强制插入"
        }
      ]
    },
    {
      "topic_id": "T5",
      "topic_name": "数据大屏与客户看板",
      "importance": "核心",
      "time_range": null,
      "discussion_summary": "XX集团增项实时供应链大屏（10/1前初版），运营提出客户成功看板需求。工作量：前端约两周，后端接口一周。",
      "decisions": [
        {
          "content": "两个需求合并，底层数据共享、展示层分开",
          "confidence": "高",
          "confidence_basis": "张伟/刘洋确认",
          "original_quote": "两个需求合并，底层数据共享、展示层分开｜张伟/刘洋｜置信度：高",
          "quote_truncated": false
        },
        {
          "content": "大屏技术方案调研（DataV vs ECharts）",
          "confidence": "高",
          "confidence_basis": "李娜负责",
          "original_quote": "大屏技术方案调研（DataV vs ECharts）｜李娜｜周四给",
          "quote_truncated": false
        },
        {
          "content": "费用申请",
          "confidence": "高",
          "confidence_basis": "林佳负责",
          "original_quote": "费用申请｜林佳",
          "quote_truncated": false
        }
      ],
      "action_items": [
        {
          "task": "整合需求出PRD",
          "owner": "张伟",
          "owner_note": null,
          "deadline": "下周二",
          "original_text": "整合需求出PRD｜张伟｜下周二"
        },
        {
          "task": "大屏设计调研",
          "owner": "陈涛",
          "owner_note": null,
          "deadline": "三天后初步方案",
          "original_text": "大屏设计调研｜陈涛｜三天后初步方案"
        }
      ],
      "risks": [
        {
          "description": "设计资源冲突（一设计师下周请假一周）",
          "tag": "风险",
          "has_disagreement": false,
          "original_text": "设计资源冲突（一设计师下周请假一周）"
        },
        {
          "description": "陈涛不熟悉大屏设计，需学习时间",
          "tag": "风险",
          "has_disagreement": false,
          "original_text": "陈涛不熟悉大屏设计，需学习时间"
        }
      ]
    },
    {
      "topic_id": "T6",
      "topic_name": "技术债",
      "importance": "核心",
      "time_range": null,
      "discussion_summary": "Q3为赶项目积累大量技术债，临时方案多，耦合严重。赵强提议Q4首月专门还债不安排新需求，待陈总批准。",
      "decisions": [
        {
          "content": "提议Q4首月专门还债，不安排新需求",
          "confidence": "中",
          "confidence_basis": "需陈总批准",
          "original_quote": "提议Q4首月专门还债，不安排新需求｜赵强｜置信度：中（需陈总批准）",
          "quote_truncated": false
        }
      ],
      "action_items": [
        {
          "task": "列技术债清单（含影响和风险）",
          "owner": "赵强",
          "owner_note": null,
          "deadline": "周五给",
          "original_text": "列技术债清单（含影响和风险）｜赵强｜周五给"
        }
      ],
      "risks": []
    },
    {
      "topic_id": "T7",
      "topic_name": "跨团队协作规范",
      "importance": "核心",
      "time_range": null,
      "discussion_summary": "讨论跨团队沟通低效问题：需求变更口头通知无文档、评审不清晰、接口文档不一致、运营信息未同步。确立四项改进规范。",
      "decisions": [
        {
          "content": "所有需求变更必须走文档，口头不算",
          "confidence": "高",
          "confidence_basis": "林佳决策，立即执行",
          "original_quote": "所有需求变更必须走文档，口头不算｜林佳｜立即执行",
          "quote_truncated": false
        },
        {
          "content": "评审前先发文档，提前看，评审只讨论疑问点",
          "confidence": "高",
          "confidence_basis": "张伟提议，立即执行",
          "original_quote": "评审前先发文档，提前看，评审只讨论疑问点｜张伟｜立即执行",
          "quote_truncated": false
        },
        {
          "content": "新接口强制用Swagger自动生成，老接口逐步补",
          "confidence": "高",
          "confidence_basis": "赵强/李娜决策，写进技术规范",
          "original_quote": "新接口强制用Swagger自动生成，老接口逐步补｜赵强/李娜｜写进技术规范",
          "quote_truncated": false
        },
        {
          "content": "活动方案必须产品+技术一起评审，运营不能直给技术",
          "confidence": "高",
          "confidence_basis": "林佳决策，立即执行",
          "original_quote": "活动方案必须产品+技术一起评审，运营不能直给技术｜林佳｜立即执行",
          "quote_truncated": false
        }
      ],
      "action_items": [
        {
          "task": "需求变更走文档",
          "owner": "全体",
          "owner_note": null,
          "deadline": "立即",
          "original_text": "需求变更走文档｜全体｜立即"
        },
        {
          "task": "接口文档用Swagger",
          "owner": "技术团队",
          "owner_note": null,
          "deadline": "新接口立即，老接口逐步",
          "original_text": "接口文档用Swagger｜技术团队｜新接口立即，老接口逐步"
        },
        {
          "task": "活动方案联合评审",
          "owner": "运营/产品/技术",
          "owner_note": null,
          "deadline": "立即",
          "original_text": "活动方案联合评审｜运营/产品/技术｜立即"
        }
      ],
      "risks": []
    }
  ],
  "timeline": [
    {"time": null, "speaker": "林佳", "content": "会议开始，Q3重点项目进展同步", "event_type": "话题转换", "topic_id": "T1"},
    {"time": null, "speaker": "赵强", "content": "坦言Q3进度紧张", "event_type": "风险节点", "topic_id": "T1"},
    {"time": null, "speaker": "孙凯", "content": "汇报用户中心迁移比预期慢一周，数据迁移工具超时", "event_type": "风险节点", "topic_id": "T2"},
    {"time": null, "speaker": "林佳", "content": "提议用户中心临时方案先保证交付", "event_type": "决策节点", "topic_id": "T2"},
    {"time": null, "speaker": "李娜", "content": "决策前端推荐接口做降级处理", "event_type": "决策节点", "topic_id": "T2"},
    {"time": null, "speaker": "刘洋", "content": "提出双十一活动页前端开发资源不足", "event_type": "话题转换", "topic_id": "T3"},
    {"time": null, "speaker": "林佳", "content": "决策前端资源重新分配——活动页优先、首页改版推迟", "event_type": "决策节点", "topic_id": "T3"},
    {"time": null, "speaker": "黄丽", "content": "汇报7日留存率从45%降至38%", "event_type": "风险节点", "topic_id": "T4"},
    {"time": null, "speaker": "林佳", "content": "决策新用户引导优先级提升，与首页改版同步做", "event_type": "决策节点", "topic_id": "T4"},
    {"time": null, "speaker": "张伟", "content": "提出XX集团增项数据大屏需求", "event_type": "话题转换", "topic_id": "T5"},
    {"time": null, "speaker": "张伟", "content": "决策大屏与客户看板需求合并、底层数据共享", "event_type": "决策节点", "topic_id": "T5"},
    {"time": null, "speaker": "赵强", "content": "提议Q4首月专门还债，不安排新需求", "event_type": "决策节点", "topic_id": "T6"},
    {"time": null, "speaker": "李娜", "content": "反馈需求变更频繁口头无文档等问题", "event_type": "话题转换", "topic_id": "T7"},
    {"time": null, "speaker": "林佳", "content": "宣布需求变更走文档、Swagger等四项跨团队协作规范", "event_type": "决策节点", "topic_id": "T7"}
  ]
}"""


def extract_json(text):
    """Extract JSON object from text, handling ```json blocks if present."""
    # Try to find ```json ... ``` block first
    m = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', text, re.DOTALL)
    if m:
        return json.loads(m.group(1))
    # Otherwise try parsing the whole text as JSON
    return json.loads(text)


def main():
    for sid in sorted(RESULTS.keys()):
        filepath = os.path.join(DATASET_DIR, f"{sid}.json")
        print(f"Updating {sid}...")

        # Parse the generated JSON
        try:
            new_json = extract_json(RESULTS[sid])
        except json.JSONDecodeError as e:
            print(f"  ERROR: Invalid JSON for {sid}: {e}")
            continue

        # Read current dataset file
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Update generated_json
        old_json = data["generated_json"]
        data["generated_json"] = new_json

        # Write back
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"  Done. generated_json updated: {len(json.dumps(new_json, ensure_ascii=False))} chars")

    print("\nAll 8 samples updated successfully!")


if __name__ == "__main__":
    main()
