import json
import os
from datetime import datetime

# 获取项目根目录
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

# 文件名常量
ERROR_FILE = os.path.join(ROOT_DIR, "reading_errors.json")
ABILITY_FILE = os.path.join(ROOT_DIR, "ability_map.json")

def init_database():
    """
    初始化数据库（第一次运行时创建空档案）
    """
    if not os.path.exists(ERROR_FILE):
        with open(ERROR_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)
    
    # 阅读理解能力图谱（基于高考评价体系+布卢姆认知目标分类）
    ability_map = {
        "词汇解码": ["语境猜词", "一词多义", "学术词汇", "词块识别"],
        "句法分析": ["长难句主干", "从句识别", "非谓语结构", "特殊句式"],
        "微观信息": ["细节定位", "数字信息", "指代关系", "事实辨认"],
        "宏观结构": ["主旨大意", "段落功能", "语篇模式", "结构逻辑"],
        "推理评价": ["隐含意义", "作者态度", "写作目的", "推断词义"],
        "策略运用": ["速读策略", "跳读定位", "主题句识别", "干扰项排除"]
    }
    
    with open(ABILITY_FILE, "w", encoding="utf-8") as f:
        json.dump(ability_map, f, ensure_ascii=False, indent=2)

def save_error(error_data):
    """
    保存一道错题
    """
    with open(ERROR_FILE, "r", encoding="utf-8") as f:
        errors = json.load(f)
    
    error_data["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    error_data["error_id"] = len(errors) + 1
    
    errors.append(error_data)
    
    with open(ERROR_FILE, "w", encoding="utf-8") as f:
        json.dump(errors, f, ensure_ascii=False, indent=2)
    
    return error_data["error_id"]

def get_all_errors():
    """获取所有错题"""
    if not os.path.exists(ERROR_FILE):
        return []
    with open(ERROR_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def get_ability_map():
    """获取能力图谱"""
    with open(ABILITY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
