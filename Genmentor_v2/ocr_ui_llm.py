#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR UI组件 - LLM增强版

支持使用LLM视觉模型识别英语试卷图片
"""

import streamlit as st
import json
import time
from PIL import Image

def ocr_ui_with_llm():
    """
    拍照识别UI组件（LLM增强版）
    """
    st.markdown("<h3 style='margin-top: 0;'>📷 拍照/上传图片识别</h3>", unsafe_allow_html=True)
    
    st.info("""
    💡 **拍照建议：**
    - 确保光线充足，图片清晰
    - 尽量正对着题目拍摄
    - 只拍摄需要识别的题目区域
    - 对于英文题目，确保字母清晰可辨
    """)
    
    uploaded_file = st.file_uploader(
        "上传错题照片（支持PNG、JPG、JPEG）",
        type=['png', 'jpg', 'jpeg'],
        help="拍摄或上传包含错题的图片，AI会自动识别文字"
    )
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption='上传的图片', use_container_width=True)
        
        if st.button("🔍 开始识别文字", type="primary"):
            # 使用混合识别（OCR + LLM）
            with st.spinner("🤖 正在使用OCR+LLM混合识别图片..."):
                try:
                    from llm_image_recognition import recognize_paper_image
                    
                    result = recognize_paper_image(uploaded_file, model="hybrid")
                    
                    if result["success"]:
                        data = result["data"]
                        recognition_method = data.get("recognition_method", "混合识别")
                        
                        st.success(f"✅ {recognition_method}成功！")
                        
                        st.subheader("🤖 AI识别结果")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("识别置信度", data.get("confidence", "中"))
                        with col2:
                            st.metric("识别方式", recognition_method)
                        
                        if data.get("question_type"):
                            st.metric("题目类型", data.get("question_type", "未知"))
                        
                        if data.get("notes"):
                            st.info(f"📝 识别说明：{data['notes']}")
                        
                        # 显示修正内容
                        corrections = data.get("corrections", [])
                        if corrections:
                            st.success(f"✨ LLM已修正 {len(corrections)} 处内容：")
                            for idx, correction in enumerate(corrections, 1):
                                with st.expander(f"修正 #{idx} - {correction.get('location', '未知位置')}", expanded=False):
                                    st.markdown(f"**原文：** {correction.get('original', 'N/A')}")
                                    st.markdown(f"**修正后：** {correction.get('corrected', 'N/A')}")
                                    st.markdown(f"**原因：** {correction.get('reason', 'N/A')}")
                        
                        # 显示不确定的部分
                        uncertain_parts = data.get("uncertain_parts", [])
                        if uncertain_parts:
                            st.warning(f"⚠️ 发现 {len(uncertain_parts)} 处不确定内容，请仔细核对：")
                            for idx, part in enumerate(uncertain_parts, 1):
                                with st.expander(f"不确定内容 #{idx} - {part.get('location', '未知位置')}", expanded=True):
                                    st.markdown(f"**识别到的文字：** {part.get('original_text', 'N/A')}")
                                    st.markdown(f"**建议的正确文字：** {part.get('suggested_text', 'N/A')}")
                                    st.markdown(f"**不确定原因：** {part.get('reason', 'N/A')}")
                        
                        st.markdown("### ✏️ 编辑识别结果")
                        
                        edited_article = st.text_area(
                            "文章内容", 
                            value=data.get("article", ""), 
                            height=200,
                            help="GLM-4V识别的文章内容，可以手动修正"
                        )
                        
                        edited_question = st.text_area(
                            "题目", 
                            value=data.get("question", ""), 
                            height=100,
                            help="GLM-4V识别的题目内容"
                        )
                        
                        options = data.get("options", {})
                        col1, col2 = st.columns(2)
                        with col1:
                            edited_option_a = st.text_input("选项A", value=options.get("A", ""))
                            edited_option_b = st.text_input("选项B", value=options.get("B", ""))
                        with col2:
                            edited_option_c = st.text_input("选项C", value=options.get("C", ""))
                            edited_option_d = st.text_input("选项D", value=options.get("D", ""))
                        
                        parsed = {
                            "article": edited_article,
                            "question": edited_question,
                            "options": {
                                "A": edited_option_a,
                                "B": edited_option_b,
                                "C": edited_option_c,
                                "D": edited_option_d
                            }
                        }
                        
                        st.subheader("📋 JSON格式预览")
                        
                        json_data = {
                            "id": f"glm4v_{int(time.time())}",
                            "article_summary": edited_article[:100] + "..." if edited_article else "",
                            "full_article": edited_article,
                            "question": edited_question,
                            "options": parsed["options"],
                            "correct_answer": "",
                            "student_answer": "",
                            "recognition_method": "GLM-4V",
                            "confidence": data.get("confidence", "中"),
                            "question_type": data.get("question_type", ""),
                            "analysis": {
                                "textual_evidence": "",
                                "distractor_analysis": "",
                                "cognitive_diagnosis": "",
                                "remedial_plan": ""
                            },
                            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                            "difficulty": "medium",
                            "ability_dimensions": {
                                "vocabulary": 0.5,
                                "grammar": 0.5,
                                "inference": 0.5,
                                "main_idea": 0.5,
                                "details": 0.5,
                                "vocabulary_in_context": 0.5
                            }
                        }
                        
                        json_str = json.dumps(json_data, ensure_ascii=False, indent=2)
                        with st.expander("查看JSON数据", expanded=False):
                            st.code(json_str, language="json")
                        
                        st.info("💡 GLM-4V识别结果已自动填入，请检查并修正后点击一键填充")
                        
                        return parsed
                    else:
                        # GLM-4V失败，自动降级到LLM文本模式
                        st.warning("⚠️ GLM-4V识别失败，自动降级到LLM智能识别...")
                        
                        with st.spinner("🤖 LLM正在智能识别图片中的内容..."):
                            result = recognize_paper_image(uploaded_file, use_vision=False)
                            
                            if result["success"]:
                                st.success("✅ LLM智能识别成功！")
                                
                                data = result["data"]
                                
                                st.subheader("🤖 AI识别结果")
                                
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.metric("识别置信度", data.get("confidence", "中"))
                                with col2:
                                    st.metric("题目类型", data.get("question_type", "未知"))
                                
                                if data.get("notes"):
                                    st.info(f"📝 识别说明：{data['notes']}")
                                
                                st.markdown("### ✏️ 编辑识别结果")
                                
                                edited_article = st.text_area(
                                    "文章内容", 
                                    value=data.get("article", ""), 
                                    height=200,
                                    help="LLM识别的文章内容，可以手动修正"
                                )
                                
                                edited_question = st.text_area(
                                    "题目", 
                                    value=data.get("question", ""), 
                                    height=100,
                                    help="LLM识别的题目内容"
                                )
                                
                                options = data.get("options", {})
                                col1, col2 = st.columns(2)
                                with col1:
                                    edited_option_a = st.text_input("选项A", value=options.get("A", ""))
                                    edited_option_b = st.text_input("选项B", value=options.get("B", ""))
                                with col2:
                                    edited_option_c = st.text_input("选项C", value=options.get("C", ""))
                                    edited_option_d = st.text_input("选项D", value=options.get("D", ""))
                                
                                parsed = {
                                    "article": edited_article,
                                    "question": edited_question,
                                    "options": {
                                        "A": edited_option_a,
                                        "B": edited_option_b,
                                        "C": edited_option_c,
                                        "D": edited_option_d
                                    }
                                }
                                
                                st.subheader("📋 JSON格式预览")
                                
                                json_data = {
                                    "id": f"llm_{int(time.time())}",
                                    "article_summary": edited_article[:100] + "..." if edited_article else "",
                                    "full_article": edited_article,
                                    "question": edited_question,
                                    "options": parsed["options"],
                                    "correct_answer": "",
                                    "student_answer": "",
                                    "recognition_method": "LLM",
                                    "confidence": data.get("confidence", "中"),
                                    "question_type": data.get("question_type", ""),
                                    "analysis": {
                                        "textual_evidence": "",
                                        "distractor_analysis": "",
                                        "cognitive_diagnosis": "",
                                        "remedial_plan": ""
                                    },
                                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                                    "difficulty": "medium",
                                    "ability_dimensions": {
                                        "vocabulary": 0.5,
                                        "grammar": 0.5,
                                        "inference": 0.5,
                                        "main_idea": 0.5,
                                        "details": 0.5,
                                        "vocabulary_in_context": 0.5
                                    }
                                }
                                
                                json_str = json.dumps(json_data, ensure_ascii=False, indent=2)
                                with st.expander("查看JSON数据", expanded=False):
                                    st.code(json_str, language="json")
                                
                                st.info("💡 LLM识别结果已自动填入，请检查并修正后点击一键填充")
                                
                                return parsed
                            else:
                                st.error(f"❌ LLM识别失败: {result.get('error', '未知错误')}")
                                st.info("💡 请检查API配置或尝试使用传统OCR识别")
                                
                except Exception as e:
                    st.error(f"❌ 识别出错: {e}")
                    st.info("💡 请检查环境配置")
    
    return None

if __name__ == "__main__":
    print("OCR UI组件 - LLM增强版")
    print("请在Streamlit应用中使用此模块")
