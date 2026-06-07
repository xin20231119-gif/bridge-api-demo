import json
import os
from typing import List, Dict, Any

_DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/knowledge_base.json")

def _load() -> Dict[str, Any]:
    with open(_DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def get_repair_methods(defects: List[str]) -> List[Dict[str, Any]]:
    """根据病害类型列表，返回去重后的相关维修方法。"""
    data = _load()
    methods = data.get("repair_methods", {})
    result = []
    seen = set()
    for defect in defects:
        for m in methods.get(defect, []):
            key = m["method"]
            if key not in seen:
                seen.add(key)
                result.append({**m, "for_defect": defect})
    return result

def get_cause_analysis(defects: List[str]) -> Dict[str, str]:
    """返回与病害类型最相关的成因分析模板（取第一个匹配）。"""
    data = _load()
    templates = data.get("cause_analysis_templates", {})
    for defect in defects:
        if defect in templates:
            return templates[defect]
    return {
        "primary": "长期荷载与环境侵蚀共同作用导致结构性能退化",
        "secondary": "气候条件与使用强度加速了病害发展",
        "historical": "历史维修资料显示该类病害具有一定复发性"
    }
