from fastapi import APIRouter, HTTPException
from models import (
    PlanRequest, PlanResponse,
    HistoryRecord, CauseAnalysis, RepairPlan,
    ComparisonRow
)
from services.knowledge import get_repair_methods, get_cause_analysis
from services.history import get_history
from services.ai_generator import generate_analysis
from services.scoring import calc_weights, score_plans, pick_recommendation

router = APIRouter()


@router.post("/api/generate-plan", response_model=PlanResponse)
async def generate_plan(req: PlanRequest):
    try:
        # 1. 查历史检测记录
        hist_data = get_history(req.bridge_id)
        history_records = hist_data["records"]
        trend_warning = hist_data["trend_warning"]

        # 2. 查知识库维修方法
        repair_methods = get_repair_methods(req.defects)

        # 3. 获取成因分析模板
        cause_template = get_cause_analysis(req.defects)

        # 4. 调用 Claude 生成分析
        ai_result = generate_analysis(
            bridge_name=req.bridge_name,
            structure_type=req.structure_type,
            defects=req.defects,
            locations=req.locations,
            severity=req.severity,
            params=req.params.dict(),
            repair_methods=repair_methods,
            cause_template=cause_template,
            history_records=history_records
        )

        # 5. 解析 AI 返回内容
        cause_analysis = CauseAnalysis(**ai_result["cause_analysis"])
        plans = [RepairPlan(**p) for p in ai_result["plans"]]
        comparison = [ComparisonRow(**c) for c in ai_result["comparison"]]

        # 6. 计算权重和评分
        weights = calc_weights(req.params)
        scored_plans = score_plans(plans, comparison, weights)
        recommendation = pick_recommendation(scored_plans, weights)

        return PlanResponse(
            status="success",
            bridge_id=req.bridge_id,
            bridge_name=req.bridge_name,
            history=[HistoryRecord(**r) for r in history_records],
            trend_warning=trend_warning,
            cause_analysis=cause_analysis,
            plans=plans,
            comparison=comparison,
            weights=weights,
            scored_plans=scored_plans,
            recommendation=recommendation
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成方案失败：{str(e)}")
