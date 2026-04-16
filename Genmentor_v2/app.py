#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ReadingMentor - 错题驱动型英语阅读导师

主应用入口，负责界面展示和用户交互

功能：
- 错题录入（手动录入和拍照识别）
- AI精细化诊断分析
- 能力诊断图谱展示
- 错题档案管理
- 知识库检索
"""

import streamlit as st
import json
from error_database import init_database, save_error, get_all_errors, get_ability_map
from ai_analyzer import analyze_reading_error, recommend_exercises
import pandas as pd
import plotly.express as px

# 检查OCR库是否可用（延迟加载，不初始化）
OCR_AVAILABLE = False

# 初始化session state
"""初始化Streamlit会话状态，存储用户输入和状态信息"""
if 'article_summary' not in st.session_state:
    st.session_state.article_summary = ''
if 'full_article' not in st.session_state:
    st.session_state.full_article = ''
if 'question_text' not in st.session_state:
    st.session_state.question_text = ''
if 'opt_a' not in st.session_state:
    st.session_state.opt_a = ''
if 'opt_b' not in st.session_state:
    st.session_state.opt_b = ''
if 'opt_c' not in st.session_state:
    st.session_state.opt_c = ''
if 'opt_d' not in st.session_state:
    st.session_state.opt_d = ''
if 'ocr_triggered' not in st.session_state:
    st.session_state.ocr_triggered = False
if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = None
if 'error_data' not in st.session_state:
    st.session_state.error_data = None
if 'error_id' not in st.session_state:
    st.session_state.error_id = None
if 'show_results' not in st.session_state:
    st.session_state.show_results = False
if 'exercise_answers' not in st.session_state:
    st.session_state.exercise_answers = {}
if 'exercise_results' not in st.session_state:
    st.session_state.exercise_results = {}

def get_ocr_ui():
    """延迟加载OCR UI，只在需要时才导入
    
    Returns:
        function or None: OCR UI函数或None（如果导入失败）
    """
    try:
        from ocr_ui_llm import ocr_ui_with_llm
        return ocr_ui_with_llm
    except Exception as e:
        try:
            from ocr_helper import ocr_ui
            return ocr_ui
        except Exception as e2:
            return None

def parse_ocr_text(text):
    """从OCR识别的文本中解析题目和选项
    
    Args:
        text (str): OCR识别的文本
        
    Returns:
        dict: 解析后的题目、选项和文章内容
    """
    import re
    result = {
        "question": "",
        "options": {"A": "", "B": "", "C": "", "D": ""},
        "article": ""
    }
    
    if not text:
        return result
    
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # 识别选项
    option_pattern = re.compile(r'^([A-D])[.\)\s]*(.+)$', re.IGNORECASE)
    
    options_found = []
    non_option_lines = []
    
    for line in lines:
        match = option_pattern.match(line)
        if match:
            opt_letter = match.group(1).upper()
            opt_text = match.group(2).strip()
            options_found.append((opt_letter, opt_text))
        else:
            non_option_lines.append(line)
    
    # 填充选项
    for opt_letter, opt_text in options_found:
        if opt_letter in result["options"]:
            result["options"][opt_letter] = opt_text
    
    # 题目通常在选项之前
    if non_option_lines:
        result["question"] = '\n'.join(non_option_lines)
    
    # 如果有很多行，可能包含文章
    if len(non_option_lines) > 5:
        result["article"] = '\n'.join(non_option_lines[:10])
    
    return result

# 页面配置
st.set_page_config(page_title="ReadingMentor 阅读错题导师", 
                   page_icon="📖", 
                   layout="wide",
                   initial_sidebar_state="expanded")

# 自定义CSS样式 - 活泼友好的教育风格
st.markdown("""
<style>
    /* 全局样式 - 确保所有文字都是黑色 */
    html, body, [class*="css"] {
        font-size: 17px !important;
        color: #000000 !important;
    }
    
    /* 所有文本元素强制黑色 */
    p, div, span, li, label, input, textarea {
        color: #000000 !important;
    }
    
    /* 主背景 - 清新渐变 */
    .stApp {
        background: linear-gradient(135deg, #e0f7fa 0%, #f3e5f5 50%, #fff3e0 100%);
    }
    
    /* 标题样式 - 活泼可爱，文字黑色 */
    h1 {
        font-size: 2.4rem !important;
        font-weight: 800 !important;
        color: #000000 !important;
        text-align: center;
        padding-bottom: 1rem;
        margin-bottom: 1.5rem !important;
        animation: fadeIn 1s ease-in-out;
    }
    
    h2 {
        font-size: 1.7rem !important;
        font-weight: 700 !important;
        color: #4f46e5 !important;
        margin-top: 1.5rem !important;
        margin-bottom: 1rem !important;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        animation: slideInLeft 0.5s ease-out;
    }
    
    h3 {
        font-size: 1.35rem !important;
        font-weight: 700 !important;
        color: #7c3aed !important;
        margin-top: 1rem !important;
        animation: slideInLeft 0.3s ease-out;
    }
    
    h4 {
        color: #000000 !important;
    }
    
    /* 侧边栏 - 可爱粉紫渐变，文字黑色 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ede9fe 0%, #fce7f3 100%) !important;
        border-right: 3px solid #ddd6fe;
        box-shadow: 2px 0 10px rgba(139, 92, 246, 0.1);
    }
    
    [data-testid="stSidebar"] * {
        color: #000000 !important;
    }
    
    /* 按钮样式 - 多彩渐变 */
    .stButton > button {
        font-size: 1.1rem !important;
        font-weight: 700 !important;
        border-radius: 20px !important;
        border: none !important;
        padding: 0.8rem 1.8rem !important;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3);
        color: white !important;
        position: relative;
        overflow: hidden;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
    }
    
    .stButton > button:active {
        transform: translateY(0);
    }
    
    /* 按钮点击效果 */
    .stButton > button::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 5px;
        height: 5px;
        background: rgba(255, 255, 255, 0.5);
        opacity: 0;
        border-radius: 100%;
        transform: scale(1, 1) translate(-50%, -50%);
        transform-origin: 50% 50%;
    }
    
    .stButton > button:focus:not(:active)::before {
        animation: ripple 0.5s ease-out;
    }
    
    /* 主按钮 - 紫色渐变 */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    }
    
    /* 次要按钮 - 粉色渐变 */
    .stButton > button:not([kind="primary"]) {
        background: linear-gradient(135deg, #ec4899, #f472b6) !important;
    }
    
    /* 输入框 - 柔和圆角，文字黑色 */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        font-size: 1.1rem !important;
        border-radius: 16px !important;
        border: 2px solid #ddd6fe !important;
        background-color: rgba(255, 255, 255, 0.95) !important;
        color: #000000 !important;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #8b5cf6 !important;
        box-shadow: 0 0 0 4px rgba(139, 92, 246, 0.2) !important;
        color: #000000 !important;
        transform: translateY(-1px);
    }
    
    /* 输入框占位符颜色 */
    .stTextInput > div > div > input::placeholder,
    .stTextArea > div > div > textarea::placeholder {
        color: #666666 !important;
    }
    
    /* 选择框 - 文字黑色 */
    .stSelectbox > div > div {
        font-size: 1.1rem !important;
        border-radius: 16px !important;
        border: 2px solid #ddd6fe !important;
        background-color: rgba(255, 255, 255, 0.95) !important;
        color: #000000 !important;
        transition: all 0.3s ease;
    }
    
    .stSelectbox > div > div:hover {
        border-color: #8b5cf6 !important;
    }
    
    /* 选择框选项文字 */
    .stSelectbox div[data-baseweb="select"] div {
        color: #000000 !important;
    }
    
    /* 卡片/容器 - 白色半透明 + 柔和阴影，文字黑色 */
    .stContainer {
        border-radius: 20px !important;
        padding: 1.5rem !important;
        background-color: rgba(255, 255, 255, 0.95) !important;
        box-shadow: 0 8px 32px rgba(99, 102, 241, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.5);
        backdrop-filter: blur(10px);
        color: #000000 !important;
        transition: all 0.3s ease;
        animation: fadeInUp 0.5s ease-out;
    }
    
    .stContainer:hover {
        box-shadow: 0 12px 40px rgba(99, 102, 241, 0.15);
        transform: translateY(-2px);
    }
    
    /* 度量组件 - 可爱卡片，文字黑色 */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.95), rgba(249, 250, 251, 0.95)) !important;
        border: 2px solid #ddd6fe !important;
        border-radius: 20px !important;
        padding: 1.2rem !important;
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.15);
        color: #000000 !important;
        transition: all 0.3s ease;
    }
    
    [data-testid="stMetric"]:hover {
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.2);
        transform: translateY(-2px);
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 1rem !important;
        font-weight: 600 !important;
        color: #000000 !important;
    }
    
    [data-testid="stMetricValue"] {
        font-size: 1.8rem !important;
        font-weight: 800 !important;
        color: #000000 !important;
    }
    
    /* 展开器 - 文字黑色 */
    .streamlit-expanderHeader {
        font-size: 1.1rem !important;
        font-weight: 700 !important;
        color: #000000 !important;
        background-color: rgba(237, 233, 254, 0.6);
        border-radius: 12px;
        transition: all 0.3s ease;
    }
    
    .streamlit-expanderHeader:hover {
        background-color: rgba(237, 233, 254, 0.8);
    }
    
    /* 表格 - 文字黑色 */
    [data-testid="stDataFrame"] {
        font-size: 1rem !important;
        border-radius: 16px;
        overflow: hidden;
        color: #000000 !important;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
    }
    
    /* 主内容区域 */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 4rem !important;
    }
    
    /* 分割线 - 可爱渐变 */
    hr {
        border: none !important;
        height: 3px !important;
        background: linear-gradient(90deg, transparent, #6366f1, #ec4899, #f59e0b, transparent);
        margin: 2rem 0 !important;
        border-radius: 3px;
        animation: pulse 2s infinite;
    }
    
    /* 成功/警告/错误提示 - 柔和配色，文字黑色 */
    .stSuccess {
        background-color: rgba(16, 185, 129, 0.1) !important;
        border: 2px solid #10b981 !important;
        color: #000000 !important;
        border-radius: 16px !important;
        padding: 1rem !important;
        animation: slideInRight 0.5s ease-out;
    }
    
    .stInfo {
        background-color: rgba(59, 130, 246, 0.1) !important;
        border: 2px solid #3b82f6 !important;
        color: #000000 !important;
        border-radius: 16px !important;
        padding: 1rem !important;
        animation: slideInRight 0.5s ease-out;
    }
    
    .stWarning {
        background-color: rgba(245, 158, 11, 0.1) !important;
        border: 2px solid #f59e0b !important;
        color: #000000 !important;
        border-radius: 16px !important;
        padding: 1rem !important;
        animation: slideInRight 0.5s ease-out;
    }
    
    .stError {
        background-color: rgba(239, 68, 68, 0.1) !important;
        border: 2px solid #ef4444 !important;
        color: #000000 !important;
        border-radius: 16px !important;
        padding: 1rem !important;
        animation: slideInRight 0.5s ease-out;
    }
    
    /* 文件上传器 - 文字黑色 */
    [data-testid="stFileUploader"] {
        border-radius: 16px !important;
        border: 2px dashed #ddd6fe !important;
        background-color: rgba(237, 233, 254, 0.3) !important;
        color: #000000 !important;
        transition: all 0.3s ease;
    }
    
    [data-testid="stFileUploader"]:hover {
        border-color: #8b5cf6 !important;
        background-color: rgba(237, 233, 254, 0.5) !important;
    }
    
    /* 单选按钮 - 文字黑色 */
    [data-testid="stRadio"] label {
        font-weight: 600 !important;
        color: #000000 !important;
        transition: all 0.2s ease;
    }
    
    [data-testid="stRadio"] label:hover {
        color: #6366f1 !important;
    }
    
    /* 列间距优化 */
    [data-testid="column"] {
        padding: 0 0.75rem;
    }
    
    /* Markdown文字黑色 */
    .stMarkdown {
        color: #000000 !important;
    }
    
    .stMarkdown p,
    .stMarkdown div,
    .stMarkdown span {
        color: #000000 !important;
    }
    
    /* 加载动画 */
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    @keyframes pulse {
        0% {
            opacity: 0.6;
        }
        50% {
            opacity: 1;
        }
        100% {
            opacity: 0.6;
        }
    }
    
    @keyframes ripple {
        0% {
            transform: scale(0, 0);
            opacity: 0.5;
        }
        100% {
            transform: scale(20, 20);
            opacity: 0;
        }
    }
    
    /* 滚动条样式 */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(237, 233, 254, 0.5);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #4f46e5, #7c3aed);
    }
</style>
""", unsafe_allow_html=True)

# 初始化数据库
init_database()

# 生成演示数据
import demo_data
demo_data.generate_demo_data()

# 侧边栏
with st.sidebar:
    st.markdown("<h2 style='text-align: center; margin-bottom: 1.5rem;'>👩‍🎓 学习者信息</h2>", unsafe_allow_html=True)
    
    student_name = st.text_input("学生姓名", value="学生A")
    grade = st.selectbox("年级", ["高一", "高二", "高三"])
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    st.markdown("<h3 style='margin-bottom: 1rem;'>🎯 功能导航</h3>", unsafe_allow_html=True)
    page = st.radio("选择功能", ["录入错题", "能力诊断", "错题档案"], label_visibility="collapsed")

# ========== 页面1：录入错题 ==========
if page == "录入错题":
    st.title("📝 阅读错题录入与分析")
    
    st.markdown("""
    <div style='background: linear-gradient(135deg, rgba(139, 92, 246, 0.15), rgba(236, 72, 153, 0.15)); padding: 1.5rem; border-radius: 20px; margin-bottom: 1.5rem; border: 2px solid rgba(139, 92, 246, 0.3);'>
        <p style='font-size: 1.15rem; margin: 0;'><strong>💡 使用提示：</strong> 可以拍照上传错题图片自动识别，或手动输入。如有完整原文，AI诊断更精准哦！</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col2:
        ocr_ui_func = get_ocr_ui()
        if ocr_ui_func:
            parsed = ocr_ui_func()
            if parsed:
                if parsed.get("question"):
                    st.session_state.question_text = parsed["question"]
                if parsed.get("options"):
                    st.session_state.opt_a = parsed["options"].get("A", "")
                    st.session_state.opt_b = parsed["options"].get("B", "")
                    st.session_state.opt_c = parsed["options"].get("C", "")
                    st.session_state.opt_d = parsed["options"].get("D", "")
                if parsed.get("article"):
                    st.session_state.full_article = parsed["article"]
        else:
            st.info("""
            💡 OCR功能加载中...
            """)
    
    with col1:
        article_summary = st.text_area("📌 文章大意（可选）", 
                                      value=st.session_state.article_summary,
                                      placeholder="简要概括一下文章内容吧...", 
                                      height=80,
                                      key="article_summary_input")
        
        full_article = st.text_area("📄 完整阅读原文（可选，推荐填写）", 
                                   value=st.session_state.full_article,
                                   placeholder="粘贴完整文章... AI可以分析长文本，找出错题与文章结构的关系呢", 
                                   height=180,
                                   key="full_article_input")
        
        question_text = st.text_area("❓ 题目内容", 
                                     value=st.session_state.question_text,
                                     placeholder="输入错题的题目...", 
                                     height=100,
                                     key="question_input")
        
        st.markdown("#### 🎨 选项")
        opt_a = st.text_input("A. ", value=st.session_state.opt_a, key="opt_a_input")
        opt_b = st.text_input("B. ", value=st.session_state.opt_b, key="opt_b_input")
        opt_c = st.text_input("C. ", value=st.session_state.opt_c, key="opt_c_input")
        opt_d = st.text_input("D. ", value=st.session_state.opt_d, key="opt_d_input")
        
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            correct = st.selectbox("✅ 正确答案", ["A", "B", "C", "D"])
        with col_c2:
            student_choice = st.selectbox("😥 学生错选", ["A", "B", "C", "D"])
        
        options = {"A": opt_a, "B": opt_b, "C": opt_c, "D": opt_d}
        
        if st.button("🚀 开始AI诊断", type="primary", use_container_width=True):
            if not question_text.strip():
                st.error("⚠️ 请输入题目内容哦")
            else:
                with st.spinner("AI正在深度分析错因，请稍候..."):
                    analysis = analyze_reading_error(
                        question_text=question_text,
                        options=options,
                        correct_answer=correct,
                        student_answer=student_choice,
                        article_summary=article_summary,
                        full_article=full_article
                    )
                    
                    error_data = {
                        "student": student_name,
                        "grade": grade,
                        "article_summary": article_summary,
                        "full_article": full_article,
                        "question": question_text,
                        "options": options,
                        "correct_answer": correct,
                        "student_answer": student_choice,
                        "analysis": analysis
                    }
                    
                    error_id = save_error(error_data)
                    
                    # 保存分析结果到Session State
                    st.session_state.analysis_result = analysis
                    st.session_state.error_data = error_data
                    st.session_state.error_id = error_id
                    st.session_state.show_results = True
                    
                    # 重新运行页面以显示结果
                    st.rerun()

        # 显示诊断结果
        if st.session_state.get('show_results', False) and st.session_state.analysis_result:
            analysis = st.session_state.analysis_result
            error_id = st.session_state.error_id
            
            st.success(f"✅ 错题已保存（编号：{error_id}")
            
            st.subheader("🧠 AI精细化诊断报告")
            
            # 文章分析部分
            article_analysis = analysis.get("article_analysis", {})
            if article_analysis:
                st.markdown("### 📚 文章大意分析")
                
                # 深度拆解
                st.markdown("**📋 深度拆解 + 考点分析**")
                deep_analysis = article_analysis.get("deep_analysis", {})
                with st.container(border=True):
                    st.markdown(f"**文章主旨：** {deep_analysis.get('main_idea', 'N/A')}")
                    
                    paragraphs = deep_analysis.get('paragraphs', [])
                    if paragraphs:
                        st.markdown("**段落大意：**")
                        for i, para in enumerate(paragraphs, 1):
                            st.markdown(f"{i}. {para}")
                    
                    key_points = deep_analysis.get('key_points', [])
                    if key_points:
                        st.markdown("**关键信息点：**")
                        for point in key_points:
                            st.markdown(f"• {point}")
                    
                    difficult_sentences = deep_analysis.get('difficult_sentences', [])
                    if difficult_sentences:
                        st.markdown("**核心长难句：**")
                        for sent in difficult_sentences:
                            with st.expander(f"长难句解析", expanded=False):
                                st.markdown(f"**原句：** {sent.get('sentence', 'N/A')}")
                                st.markdown(f"**解析：** {sent.get('analysis', 'N/A')}")
                    
                    exam_points = deep_analysis.get('possible_exam_points', [])
                    if exam_points:
                        st.markdown("**可能的考点方向：**")
                        st.success(" | ".join(exam_points))
                
                st.markdown("<hr>", unsafe_allow_html=True)
            
            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("错因类型", analysis["error_type"])
            with c2:
                st.metric("涉及微技能", " | ".join(analysis["micro_skills"]))
            with c3:
                if analysis.get("distractor_analysis"):
                    st.metric("干扰项机制", analysis["distractor_analysis"].get("type", "N/A"))
            
            st.markdown("<hr>", unsafe_allow_html=True)
            
            st.markdown("### 📍 一、文本证据层（Textual Evidence）")
            evidence = analysis.get("textual_evidence", {})
            
            with st.container(border=True):
                st.markdown(f"**✅ 正确答案对应原文：**")
                st.text(evidence.get("correct_source", "N/A"))
                
                st.markdown(f"**🔄 对应关系分析：**")
                st.write(evidence.get("correspondence", "N/A"))
                
                if evidence.get("wrong_source") and evidence.get("wrong_source") != "无文本依据":
                    st.markdown(f"**❌ 学生误选对应：**")
                    st.text(evidence.get("wrong_source"))
                    st.error("⚠️ 学生可能误将此处信息作为答题依据")
            
            st.markdown("### 🎭 二、干扰项机制分析（Distractor Analysis）")
            distractor = analysis.get("distractor_analysis", {})
            
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                st.error(f"**干扰类型：** {distractor.get('type', 'N/A')}")
                st.markdown(f"**作用机制：** {distractor.get('mechanism', 'N/A')}")
            with col_d2:
                st.warning(f"**🧠 认知陷阱：** {distractor.get('cognitive_trap', 'N/A')}")
            
            st.markdown("### 🔍 三、认知诊断（Cognitive Diagnosis）")
            cognitive = analysis.get("cognitive_diagnosis", {})
            
            st.markdown(f"**具体断点：** {cognitive.get('breakpoint', 'N/A')}")
            
            with st.expander("🔮 学生思维路径还原（点击展开）"):
                st.markdown(f"*{cognitive.get('thought_process', 'N/A')}*")
                st.info("💡 提示：这是AI基于错误模式推测的思维过程，可用于教师了解学生认知状态")
            
            st.markdown("### 💊 四、分层补救方案（Remedial Plan）")
            remedy = analysis.get("remedial_plan", {})
            
            col_r1, col_r2, col_r3 = st.columns(3)
            with col_r1:
                st.markdown("**🔥 即时补救**")
                st.info(remedy.get("immediate", "N/A"))
            with col_r2:
                st.markdown("**📋 策略流程**")
                st.warning(remedy.get("strategy", "N/A"))
            with col_r3:
                st.markdown("**📚 知识缺口**")
                st.error(remedy.get("knowledge_gap", "N/A"))
            
            # 习题练习部分
            st.markdown("<hr>", unsafe_allow_html=True)
            st.subheader("📝 针对性习题练习")
            
            # 推荐习题
            recommended_exercises = recommend_exercises(analysis)
            
            if recommended_exercises:
                st.markdown("根据您的能力诊断结果，为您推荐以下习题：")
                
                for skill, exercises in recommended_exercises.items():
                    st.markdown(f"### 🎯 {skill}")
                    
                    for i, exercise in enumerate(exercises, 1):
                        exercise_key = f"{skill}_{i}"
                        with st.container(border=True):
                            st.markdown(f"**习题 {i}：** {exercise['question']}")
                            
                            # 显示文章（如果有）
                            if 'passage' in exercise and exercise['passage']:
                                st.markdown("**阅读材料：**")
                                st.info(exercise['passage'])
                            
                            # 显示选项
                            st.markdown("**选项：**")
                            for option in exercise['options']:
                                st.write(f"{option}")
                            
                            # 学生答题
                            user_answer = st.radio(
                                f"请选择答案（习题 {i}）：",
                                options=["A", "B", "C", "D"],
                                key=f"answer_{exercise_key}",
                                index=["A", "B", "C", "D"].index(st.session_state.exercise_answers.get(exercise_key, "A"))
                            )
                            
                            # 保存答案
                            st.session_state.exercise_answers[exercise_key] = user_answer
                            
                            # 检查答案
                            if st.button(f"检查答案（习题 {i}）", key=f"check_{exercise_key}"):
                                if user_answer == exercise['answer']:
                                    st.success("✅ 回答正确！")
                                    st.session_state.exercise_results[exercise_key] = "正确"
                                else:
                                    st.error(f"❌ 回答错误，正确答案是：{exercise['answer']}")
                                    st.session_state.exercise_results[exercise_key] = "错误"
                                st.info(f"**解析：** {exercise['explanation']}")
            else:
                st.info("暂无推荐习题，请先完成错题诊断")

# ========== 页面2：能力诊断 ==========
elif page == "能力诊断":
    st.title("📊 阅读能力诊断图谱")
    
    # 技能名称映射：AI返回的技能名称 → 能力图谱中的标准技能名称
    SKILL_MAPPING = {
        "推理判断": "隐含意义",
        "细节理解": "事实辨认",
        "同义替换识别": "细节定位",
        "事实细节理解": "事实辨认",
        "微观信息": "事实辨认",
        "推理评价": "隐含意义",
    }
    
    def map_skill_name(skill_name):
        """将AI返回的技能名称映射为标准名称"""
        skill_name = skill_name.strip()
        if skill_name in SKILL_MAPPING:
            return SKILL_MAPPING[skill_name]
        return skill_name
    
    errors = get_all_errors()
    
    if not errors:
        st.info("暂无错题数据，请先录入错题")
    else:
        skill_counts = {}
        ability_map = get_ability_map()
        
        for category, skills in ability_map.items():
            for skill in skills:
                skill_counts[skill] = 0
        
        for error in errors:
            if "analysis" in error:
                for skill in error["analysis"].get("micro_skills", []):
                    # 映射技能名称
                    mapped_skill = map_skill_name(skill)
                    if mapped_skill in skill_counts:
                        skill_counts[mapped_skill] += 1
        
        df = pd.DataFrame(list(skill_counts.items()), columns=["微技能", "错误频次"])
        df = df[df["错误频次"] > 0].sort_values("错误频次", ascending=True)
        
        if not df.empty:
            col_left, col_right = st.columns([2, 1])
            
            with col_left:
                st.subheader("能力短板可视化")
                fig = px.bar(df, 
                            x="错误频次", 
                            y="微技能", 
                            orientation="h",
                            color="错误频次",
                            color_continuous_scale=["#a855f7", "#ec4899"],
                            title="各微技能错误分布（基于错题分析）")
                fig.update_layout(
                    title_font_size=20,
                    font_size=16,
                    plot_bgcolor='rgba(255,255,255,0.5)',
                    paper_bgcolor='rgba(255,255,255,0)'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col_right:
                st.subheader("薄弱能力排序")
                st.dataframe(df.sort_values("错误频次", ascending=False), 
                           hide_index=True)
                
                weakest = df.iloc[-1]["微技能"] if not df.empty else "暂无数据"
                st.error(f"🎯 当前最需强化：**{weakest}**")
        else:
            st.info("数据积累中，请录入更多错题以生成诊断图谱")


# ========== 页面3：错题档案 ==========
elif page == "错题档案":
    st.title("📂 错题档案管理")
    
    errors = get_all_errors()
    
    if not errors:
        st.info("暂无错题记录")
    else:
        st.success(f"📚 共记录 {len(errors)} 道错题")
        
        for idx, error in enumerate(reversed(errors), 1):
            with st.expander(f"📝 错题 #{len(errors)-idx+1} | {error['timestamp']}", expanded=False):
                st.markdown(f"**👤 学生：** {error['student']} | **📅 年级：** {error['grade']}")
                
                if error.get("question"):
                    st.markdown("**❓ 题目：**")
                    st.write(error["question"])
                
                if error.get("options"):
                    opts = error["options"]
                    st.markdown("**🎨 选项：**")
                    for k, v in opts.items():
                        if v:
                            st.write(f"{k}. {v}")
                
                col_ans1, col_ans2 = st.columns(2)
                with col_ans1:
                    st.success(f"✅ 正确答案：{error.get('correct_answer', 'N/A')}")
                with col_ans2:
                    st.error(f"❌ 学生错选：{error.get('student_answer', 'N/A')}")
                
                if error.get("analysis"):
                    a = error["analysis"]
                    st.markdown("**🧠 AI诊断：**")
                    st.markdown(f"- **错因类型：** {a.get('error_type', 'N/A')}")
                    st.markdown(f"- **微技能：** {', '.join(a.get('micro_skills', []))}")
