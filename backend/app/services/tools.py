import random
from typing import Dict, Any

def mock_status_check() -> Dict[str, Any]:
    """
    [Status-Check MCP]
    模拟读取传感器数据
    """
    # 模拟正常范围和偶尔的异常
    heart_rate = random.randint(60, 100)
    spo2 = random.randint(90, 100)
    
    status = "normal"
    if spo2 < 92:
        status = "warning"
    if spo2 < 88:
        status = "critical"
        
    return {
        "heart_rate": heart_rate,
        "spo2": spo2,
        "status": status,
        "device_battery": "85%"
    }

def mock_medical_search(query: str) -> str:
    """
    [Tavily / PubMed MCP]
    模拟医学数据库查询
    """
    # 简单的关键词匹配模拟
    query = query.lower()
    
    base_response = ""
    source = ""
    
    if "als" in query or "渐冻症" in query:
        base_response = "肌萎缩侧索硬化(ALS)是一种神经系统疾病，影响大脑和脊髓的神经细胞。目前利鲁唑是FDA批准的药物之一，可延缓病情。建议定期监测呼吸功能(FVC)。"
        source = "Source: PubMed (PMID: 12345678), ALS Association Guidelines 2024"
    elif "cp" in query or "脑瘫" in query:
        base_response = "脑性麻痹(CP)是一组永久性运动障碍。康复治疗包括物理治疗、职业治疗。对于痉挛性CP，巴氯芬泵可能有效。"
        source = "Source: Lancet Neurology 2023"
    elif "头痛" in query or "疼" in query:
        base_response = "疼痛管理建议：1. 评估疼痛等级(1-10); 2. 检查姿势是否造成压迫; 3. 物理热敷或按摩; 4. 必要时联系医生调整镇痛药物。"
        source = "Source: Pain Management Nursing Guidelines"
    elif "咳" in query or "痰" in query:
        base_response = "警告：对于ALS患者，咳痰困难可能导致窒息风险。建议使用咳痰机(CoughAssist)辅助，或进行胸部物理治疗。如果血氧持续下降(<92%)，请立即就医。"
        source = "Source: Respiratory Care for Neuromuscular Diseases"
    else:
        base_response = f"关于 '{query}' 的通用医学建议：建议保持良好的营养和休息，遵循医嘱。请咨询专业医生获取具体方案。"
        source = "Source: General Medical Knowledge Base"
        
    return f"【数据库检索结果】\n{base_response}\n({source})"
