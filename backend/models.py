from pydantic import BaseModel
from typing import List, Optional


class PlanParams(BaseModel):
    budget: str        # "5万以内" / "5-20万" / "20-100万" / "100万以上"
    safety: str        # "满足基本规范" / "高于规范20%" / "最高安全等级"
    traffic: str       # "天窗内完成" / "单侧通行" / "全封闭可接受"
    duration: str      # "1周内" / "1个月内" / "工期不限"
    durability: str    # "临时（1-3年）" / "中期（5-10年）" / "根治（15年+）"
    season: str        # "全年可施工" / "避开雨季" / "仅冬季施工"


class PlanRequest(BaseModel):
    bridge_id: str
    bridge_name: str
    structure_type: str
    defects: List[str]
    locations: List[str]
    severity: str
    params: PlanParams


# --- Response models ---

class HistoryRecord(BaseModel):
    date: str
    content: str
    method: str
    cost: float
    effect: str
    inspector: str


class CauseAnalysis(BaseModel):
    primary: str
    secondary: str
    historical: str


class RepairPlan(BaseModel):
    plan_id: int
    title: str
    description: str
    pros: List[str]
    cons: List[str]
    applicable_scenarios: str
    cost: str           # e.g. "3.2万"
    duration_days: str  # e.g. "8天"
    lifespan_years: str # e.g. "5-8年"


class ComparisonRow(BaseModel):
    plan_id: int
    title: str
    tech_score: int       # 技术可行性 1-5
    economy_score: int    # 经济性 1-5
    convenience_score: int # 施工便利性 1-5
    lifespan_score: int   # 安全保障年限 1-5


class ScoreWeight(BaseModel):
    economy: float
    technical: float
    convenience: float
    lifespan: float


class ScoredPlan(BaseModel):
    plan_id: int
    title: str
    total_score: int
    economy_detail: int
    technical_detail: int
    convenience_detail: int
    lifespan_detail: int


class Recommendation(BaseModel):
    plan_id: int
    title: str
    score: int
    reason: str


class PlanResponse(BaseModel):
    status: str
    bridge_id: str
    bridge_name: str
    history: List[HistoryRecord]
    trend_warning: str
    cause_analysis: CauseAnalysis
    plans: List[RepairPlan]
    comparison: List[ComparisonRow]
    weights: ScoreWeight
    scored_plans: List[ScoredPlan]
    recommendation: Recommendation
