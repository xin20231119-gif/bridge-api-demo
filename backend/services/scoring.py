from typing import List, Dict
from models import PlanParams, RepairPlan, ComparisonRow, ScoreWeight, ScoredPlan, Recommendation


def calc_weights(params: PlanParams) -> ScoreWeight:
    """根据用户参数动态计算四项评分权重，权重之和为 1.0。"""
    economy = 0.25
    technical = 0.25
    convenience = 0.25
    lifespan = 0.25

    # 预算敏感：越紧张经济性权重越高
    if params.budget == "5万以内":
        economy = 0.30
        lifespan = 0.20
    elif params.budget == "100万以上":
        economy = 0.10
        lifespan = 0.30

    # 安全性要求
    if params.safety == "最高安全等级":
        technical = 0.35
        economy = max(economy - 0.10, 0.10)

    # 交通影响：天窗内施工对便利性权重高
    if params.traffic == "天窗内完成":
        convenience = 0.25
    elif params.traffic == "全封闭可接受":
        convenience = 0.15
        lifespan += 0.10

    # 耐久性要求
    if params.durability == "根治（15年+）":
        lifespan = max(lifespan, 0.30)
        economy = max(economy - 0.05, 0.10)

    # 归一化，确保总和为 1.0
    total = economy + technical + convenience + lifespan
    return ScoreWeight(
        economy=round(economy / total, 3),
        technical=round(technical / total, 3),
        convenience=round(convenience / total, 3),
        lifespan=round(lifespan / total, 3),
    )


def score_plans(
    plans: List[RepairPlan],
    comparison: List[ComparisonRow],
    weights: ScoreWeight
) -> List[ScoredPlan]:
    """对每个方案按权重计算加权总分（满分100）。"""
    scored = []
    for plan in plans:
        row = next((r for r in comparison if r.plan_id == plan.plan_id), None)
        if not row:
            continue
        eco_pts   = round(row.economy_score      / 5 * 100 * weights.economy, 1)
        tech_pts  = round(row.tech_score         / 5 * 100 * weights.technical, 1)
        conv_pts  = round(row.convenience_score  / 5 * 100 * weights.convenience, 1)
        life_pts  = round(row.lifespan_score     / 5 * 100 * weights.lifespan, 1)
        total     = round(eco_pts + tech_pts + conv_pts + life_pts)
        scored.append(ScoredPlan(
            plan_id=plan.plan_id,
            title=plan.title,
            total_score=total,
            economy_detail=round(eco_pts),
            technical_detail=round(tech_pts),
            convenience_detail=round(conv_pts),
            lifespan_detail=round(life_pts),
        ))
    return sorted(scored, key=lambda x: x.total_score, reverse=True)


def pick_recommendation(
    scored_plans: List[ScoredPlan],
    weights: ScoreWeight
) -> Recommendation:
    """选出综合评分最高的方案，生成推荐理由。"""
    best = scored_plans[0]
    others = scored_plans[1:]

    # 构造权重说明
    weight_desc = []
    if weights.economy >= 0.28:
        weight_desc.append("经济性优先")
    if weights.technical >= 0.30:
        weight_desc.append("技术安全优先")
    if weights.convenience >= 0.24:
        weight_desc.append("施工便利优先")
    if weights.lifespan >= 0.28:
        weight_desc.append("耐久性优先")
    weight_str = "、".join(weight_desc) if weight_desc else "均衡权重"

    # 排除理由
    exclude_parts = []
    for o in others:
        gap = best.total_score - o.total_score
        exclude_parts.append(f"{o.title}（{o.total_score}分，差{gap}分）")
    exclude_str = "；".join(exclude_parts) if exclude_parts else ""

    reason = (
        f"基于您设定的参数，系统按{weight_str}动态调整权重后，"
        f"{best.title}综合评分{best.total_score}分位居第一。"
    )
    if exclude_str:
        reason += f"其余方案：{exclude_str}，综合表现逊于推荐方案。"

    return Recommendation(
        plan_id=best.plan_id,
        title=best.title,
        score=best.total_score,
        reason=reason
    )
