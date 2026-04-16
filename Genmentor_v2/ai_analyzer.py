import json
from openai import OpenAI
import os
from dotenv import load_dotenv
from exercise_database import get_exercises_by_skill, get_all_skill_types

# 加载环境变量
load_dotenv()

# ==================== Kimi API 配置 ====================
API_KEY = os.getenv("KIMI_API_KEY", "sk-Lc44WoEuPNrhkwHxMtz3bREXKGmES8HuTqsYrauJtC0gojCU")
BASE_URL = os.getenv("KIMI_BASE_URL", "https://api.moonshot.cn/v1")
MODEL = os.getenv("KIMI_MODEL", "moonshot-v1-8k")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

# 导入RAG知识库检索（如果文件不存在会优雅降级）
try:
    from knowledge_retriever import retrieve_relevant_knowledge, format_knowledge_for_prompt
    RAG_AVAILABLE = True
except ImportError:
    RAG_AVAILABLE = False
    print("⚠️ 知识库检索模块未找到，将使用基础诊断模式")

def analyze_reading_error(question_text, options, correct_answer, 
                         student_answer, article_summary="", full_article=""):
    """
    精细化错题诊断：结合RAG知识库+文本证据分析
    """
    
    # ========== 第一步：RAG检索（如果可用）==========
    knowledge_context = ""
    kb_files = ["knowledge_base_complete.json", "knowledge_base_2025_complete.json", "knowledge_base.json"]
    kb_available = any(os.path.exists(f) for f in kb_files)
    
    if RAG_AVAILABLE and kb_available:
        try:
            # 快速预分析用于确定检索关键词
            preliminary = {"micro_skill": "推理判断", "error_type": "过度推断"}
            
            retrieved = retrieve_relevant_knowledge(
                question_text, 
                error_type=preliminary["error_type"],
                micro_skill=preliminary["micro_skill"]
            )
            knowledge_context = format_knowledge_for_prompt(retrieved)
        except Exception as e:
            print(f"⚠️ RAG检索失败: {e}")
            knowledge_context = "（知识库检索暂时不可用）"
    else:
        knowledge_context = "（知识库未配置）"

    # 清理文本中的无效字符，避免编码错误
    def clean_text_for_prompt(text):
        if not text:
            return text
        try:
            # 尝试将文本转换为字符串
            if not isinstance(text, str):
                text = str(text)
            # 只保留有效的UTF-8字符
            cleaned = []
            for char in text:
                try:
                    # 检查字符是否有效
                    if ord(char) <= 0x10FFFF and (char.isprintable() or char in '\t\n\r'):
                        cleaned.append(char)
                except:
                    # 跳过无法处理的字符
                    pass
            return ''.join(cleaned)
        except Exception:
            # 如果处理失败，返回空字符串
            return ""
    
    # 清理所有输入文本
    question_text = clean_text_for_prompt(question_text)
    article_summary = clean_text_for_prompt(article_summary)
    full_article = clean_text_for_prompt(full_article)
    
    # 清理选项
    cleaned_options = {}
    for key, value in options.items():
        cleaned_options[key] = clean_text_for_prompt(value)
    options = cleaned_options

    # 构建更简洁的JSON输出模板，减少格式错误的可能性
    json_template = '''{
  "error_type": "错因类型",
  "micro_skills": ["技能1"],
  "curriculum_standards": ["标准1"],
  "article_analysis": {
    "deep_analysis": {
      "main_idea": "文章主旨",
      "paragraphs": ["段落1"],
      "key_points": ["关键点1"],
      "difficult_sentences": [],
      "possible_exam_points": ["考点1"]
    }
  },
  "textual_evidence": {
    "correct_source": "正确原文",
    "correspondence": "对应关系",
    "wrong_source": "错误原文"
  },
  "distractor_analysis": {
    "type": "干扰类型",
    "mechanism": "作用机制",
    "cognitive_trap": "认知陷阱"
  },
  "cognitive_diagnosis": {
    "breakpoint": "认知断点",
    "thought_process": "思维路径",
    "curriculum_connection": "课标关联"
  },
  "remedial_plan": {
    "immediate": "即时修复",
    "strategy": "策略流程",
    "knowledge_gap": "知识缺口",
    "curriculum_improvement": "课标提升"
  }
}'''

    # 构建极简的prompt
    prompt = f"""请分析以下英语阅读题并返回JSON格式结果。

阅读材料：{full_article[:500] if full_article else article_summary[:500]}
题目：{question_text[:200]}
选项：A.{options.get('A', '')[:100]} B.{options.get('B', '')[:100]} C.{options.get('C', '')[:100]} D.{options.get('D', '')[:100]}
正确答案：{correct_answer}
学生答案：{student_answer}

请按照以下JSON格式返回分析结果，只需要填充关键信息：

{json_template}

重要要求：
1. 只返回纯JSON格式，不要添加任何其他文字
2. 确保JSON格式完全正确，使用双引号
3. 所有字段都必须存在，不能为空
4. 深度拆解部分要包含文章主旨、段落大意、关键信息点和考点方向
5. 确保JSON语法正确，特别是逗号和括号的使用
"""
    
    # 检查prompt长度
    print(f"Prompt length: {len(prompt)} characters")
    
    # 限制prompt长度
    if len(prompt) > 3000:
        print("⚠️ Prompt过长，将进行截断")
        prompt = prompt[:3000]
        print(f"截断后长度: {len(prompt)} characters")
    
    # ========== 第三步：调用AI ==========
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "你是一位严谨的高中英语教研员，擅长文本细读（close reading）和认知诊断。分析必须基于具体文本证据，拒绝泛泛而谈。请严格按照要求的JSON格式返回结果，确保语法正确。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=1500
        )
        
        content = response.choices[0].message.content
        
        # 打印返回的内容，用于调试
        print("AI response:", content[:500], "..." if len(content) > 500 else "")
        
        # 清理可能的markdown代码块标记
        content = content.replace("```json", "").replace("```", "").strip()
        
        # 清理可能的格式问题
        content = content.replace('“', '"').replace('”', '"')  # 替换中文引号
        content = content.replace("'", '"')  # 统一使用双引号
        content = content.replace('：', ':')  # 替换中文冒号
        content = content.replace('，', ',')  # 替换中文逗号
        content = content.replace('。', '.')  # 替换中文句号
        
        # 尝试解析JSON，如果失败则进行更严格的清理
        try:
            result = json.loads(content)
            return result
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            # 尝试更严格的清理
            try:
                # 移除所有非ASCII字符
                content = ''.join(char for char in content if ord(char) < 128)
                # 移除多余的空格和换行
                content = ' '.join(content.split())
                # 尝试再次解析
                result = json.loads(content)
                return result
            except Exception as e2:
                print(f"二次解析失败: {e2}")
                # 尝试使用更宽松的解析方式
                try:
                    # 移除可能的注释和无效字符
                    import re
                    # 移除单行注释
                    content = re.sub(r'//.*', '', content)
                    # 移除多行注释
                    content = re.sub(r'/\*[\s\S]*?\*/', '', content)
                    # 尝试再次解析
                    result = json.loads(content)
                    return result
                except Exception as e3:
                    print(f"三次解析失败: {e3}")
                    # 如果仍然失败，返回降级结果
                    raise
        
    except Exception as e:
        # 安全处理错误信息，避免Unicode解码错误
        try:
            # 直接使用repr()来获取错误的字符串表示，避免编码问题
            error_repr = repr(e)
            # 使用纯英文打印，避免编码问题
            print("Error in AI call:", error_repr)
        except Exception:
            # 如果repr()也失败，使用固定的错误信息
            print("Error in AI call: Unknown error")
        
        # 安全处理错误信息
        error_message = ""
        try:
            error_message = repr(e)[:100]
        except Exception:
            error_message = "Encoding error"
        
        # 降级返回结构化数据，确保前端不崩溃
        return {
            "error_type": "分析服务暂时不可用",
            "micro_skills": ["待诊断"],
            "curriculum_standards": ["待诊断"],
            "article_analysis": {
                "deep_analysis": {
                    "main_idea": "待分析",
                    "paragraphs": [],
                    "key_points": [],
                    "difficult_sentences": [],
                    "possible_exam_points": []
                }
            },
            "textual_evidence": {
                "correct_source": "",
                "correspondence": "",
                "wrong_source": ""
            },
            "distractor_analysis": {
                "type": "",
                "mechanism": "",
                "cognitive_trap": ""
            },
            "cognitive_diagnosis": {
                "breakpoint": "",
                "thought_process": "",
                "curriculum_connection": ""
            },
            "remedial_plan": {
                "immediate": "",
                "strategy": "",
                "knowledge_gap": "",
                "curriculum_improvement": ""
            }
        }

# 测试代码（直接运行此文件时执行）
if __name__ == "__main__":
    test_result = analyze_reading_error(
        question_text="What does the underlined word 'abundant' mean in paragraph 2?",
        options={"A": "scarce", "B": "plentiful", "C": "expensive", "D": "useless"},
        correct_answer="B",
        student_answer="A",
        article_summary="The passage discusses water resources in Africa.",
        full_article="Water is essential for life. In Africa, water resources are abundant in some regions but scarce in others. This uneven distribution leads to significant challenges in agriculture and daily life."
    )
    print(json.dumps(test_result, ensure_ascii=False, indent=2))

# 推荐习题函数
def recommend_exercises(analysis_result):
    """根据诊断结果推荐习题"""
    recommended_exercises = {}
    
    # 获取诊断中的能力类型
    micro_skills = analysis_result.get("micro_skills", [])
    curriculum_standards = analysis_result.get("curriculum_standards", [])
    
    # 合并所有能力类型
    all_skills = micro_skills + curriculum_standards
    
    # 去重
    unique_skills = list(set(all_skills))
    
    # 为每个能力类型推荐习题
    for skill in unique_skills:
        # 映射能力类型到习题数据库中的类型
        skill_mapping = {
            "词汇理解": "词汇理解",
            "语法运用": "语法运用",
            "阅读理解": "阅读理解-主旨大意",
            "主旨大意": "阅读理解-主旨大意",
            "细节理解": "阅读理解-细节理解",
            "推理判断": "阅读理解-推理判断",
            "语境词汇": "阅读理解-语境词汇",
            "文本结构": "阅读理解-文本结构",
            "作者意图": "阅读理解-作者意图",
            "待诊断": "阅读理解-主旨大意"  # 处理降级情况
        }
        
        # 查找对应的习题类型
        exercise_type = skill_mapping.get(skill, skill)
        
        # 获取习题
        exercises = get_exercises_by_skill(exercise_type)
        if exercises:
            recommended_exercises[skill] = exercises
    
    # 如果没有推荐习题，添加一些默认习题
    if not recommended_exercises:
        # 添加一些基础习题
        default_exercises = get_exercises_by_skill("词汇理解", limit=1) + get_exercises_by_skill("阅读理解-主旨大意", limit=1)
        if default_exercises:
            recommended_exercises["基础练习"] = default_exercises
    
    return recommended_exercises
