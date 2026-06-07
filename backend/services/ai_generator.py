import os
import json
import anthropic
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

_client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def generate_analysis(
    bridge_name: str,
    structure_type: str,
    defects: List[str],
    locations: List[str],
    severity: str,
    params: Dict[str, str],
    repair_methods: List[Dict[str, Any]],
    cause_template: Dict[str, str],
    history_records: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    调用 Claude claude-sonnet-4-6 生成:
      - cause_analysis: 精炼后的病害成因分析
      - plans: 1-3 个整治方案（含优缺点、适用场景、费用工期预估）
      - comparison: 各方案四维星级评分
    返回原始 dict，由 router 拼装为 PlanResponse。
    """

    methods_summary = "\n".join(
        f"- {m['method']}（适用病害：{m.get('for_defect','')}）：{m['description']}"
        f"  费用：{m['cost_range']}，工期：{m['duration_days']}天，有效期：{m['lifespan_years']}年"
        for m in repair_methods
    )
    history_summary = "\n".join(
        f"- {r['date']} {r['content']}，方式：{r['method']}，费用：{r['cost']}万，效果：{r['effect']}"
        for r in history_records
    ) or "暂无历史整治记录"

    prompt = f"""你是一位桥梁维修专家，请根据以下信息生成整治方案分析报告。

## 桥梁信息
- 桥梁名称：{bridge_name}
- 结构类型：{structure_type}
- 病害部位：{', '.join(locations)}
- 病害类型：{', '.join(defects)}
- 严重程度：{severity}

## 用户参数偏好
- 成本预算：{params.get('budget')}
- 安全性要求：{params.get('safety')}
- 交通影响限制：{params.get('traffic')}
- 工期要求：{params.get('duration')}
- 维修耐久性：{params.get('durability')}
- 施工季节：{params.get('season')}

## 知识库中的可用维修方法
{methods_summary}

## 历史整治记录
{history_summary}

## 参考成因分析
- 主要成因：{cause_template.get('primary', '')}
- 诱发因素：{cause_template.get('secondary', '')}
- 历史关联：{cause_template.get('historical', '')}

请严格按照以下 JSON 格式返回，不要输出任何其他内容：

{{
  "cause_analysis": {{
    "primary": "结合本桥具体情况精炼的主要成因（1-2句）",
    "secondary": "结合本桥具体情况的诱发因素（1句）",
    "historical": "结合历史记录的历史关联说明（1句）"
  }},
  "plans": [
    {{
      "plan_id": 1,
      "title": "方案名称（4-8字）",
      "description": "施工工艺描述（2-3句，结合本桥具体情况）",
      "pros": ["优点1", "优点2", "优点3"],
      "cons": ["缺点1", "缺点2"],
      "applicable_scenarios": "适用场景说明（1句）",
      "cost": "费用估算（如：3.2万）",
      "duration_days": "工期（如：8天）",
      "lifespan_years": "有效年限（如：5-8年）"
    }}
  ],
  "comparison": [
    {{
      "plan_id": 1,
      "title": "方案名称",
      "tech_score": 4,
      "economy_score": 5,
      "convenience_score": 5,
      "lifespan_score": 3
    }}
  ]
}}

要求：
1. 生成 2-3 个方案，从经济性到彻底性由低到高排列
2. 方案必须切实可行，费用和工期要符合实际
3. 对比表格中各维度评分为 1-5 分（1最差，5最好）
4. 所有方案的 plan_id 从 1 开始连续编号
5. comparison 数组和 plans 数组的 plan_id 必须一一对应"""

    message = _client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = message.content[0].text.strip()
    # 去掉可能的 markdown 代码块包裹
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw)
