import io
import re
import sys
import json
from PIL import Image, ImageEnhance, ImageFilter
import streamlit as st

def is_ocr_available():
    """运行时检查OCR库是否可用"""
    try:
        from paddleocr import PaddleOCR
        return True
    except ImportError:
        pass
    try:
        import easyocr
        return True
    except ImportError:
        pass
    return False

def preprocess_image(image, is_english=False):
    """图片预处理，提高OCR识别准确率
    
    Args:
        image: PIL Image对象
        is_english: 是否主要是英文文本
        
    Returns:
        处理后的PIL Image对象
    """
    try:
        # 转换为灰度图
        if image.mode != 'L':
            image = image.convert('L')
        
        # 根据文本类型调整预处理参数
        if is_english:
            # 英文文本优化
            # 提高对比度（英文需要更高的对比度）
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(2.5)
            
            # 适当提高亮度
            enhancer = ImageEnhance.Brightness(image)
            image = enhancer.enhance(1.3)
            
            # 锐化（英文文本更需要锐化）
            image = image.filter(ImageFilter.SHARPEN)
            image = image.filter(ImageFilter.SHARPEN)  # 双重锐化
        else:
            # 中文文本优化
            # 提高对比度
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(2.0)
            
            # 提高亮度
            enhancer = ImageEnhance.Brightness(image)
            image = enhancer.enhance(1.2)
            
            # 轻微锐化
            image = image.filter(ImageFilter.SHARPEN)
        
        # 二值化处理（可选）
        # threshold = 128
        # image = image.point(lambda x: 255 if x > threshold else 0, '1')
        
        return image
    except Exception as e:
        print(f"图片预处理失败: {e}")
        return image

def clean_text(text):
    """清理识别结果中的乱码和特殊字符
    
    Args:
        text: 识别的原始文本
        
    Returns:
        清理后的文本
    """
    if not text:
        return text
    
    # 移除零宽字符和不可见字符
    text = ''.join(char for char in text if ord(char) > 31 or char in '\t\n\r')
    
    # 清理连续的空格
    text = re.sub(r'\s+', ' ', text)
    
    # 清理连续的换行
    text = re.sub(r'\n+', '\n', text)
    
    # 移除行首行尾空格
    lines = text.split('\n')
    cleaned_lines = [line.strip() for line in lines]
    text = '\n'.join(cleaned_lines)
    
    # 处理英文特殊情况
    # 修复常见的OCR错误
    replacements = {
        '\u00e2\u0080\u0099': "'",  # 右单引号
        '\u00e2\u0080\u0093': "-",   # 短破折号
        '\u00e2\u0080\u0094': "--",  # 长破折号
        '\u00c3\u00a9': "é",        # é
        '\u00c3\u00a8': "è",        # è
        '\u00c3\u00a0': "à",        # à
        '\u00c3\u00b9': "ù",        # ù
        '\u00c3\u00a2': "â",        # â
        '\u00c3\u00a4': "ä",        # ä
        '\u00c3\u00b4': "ô",        # ô
        '\u00c3\u00b6': "ö",        # ö
        '\u00c3\u00bc': "ü",        # ü
        '\u00c3\u0080': "À",        # À
        '\u00c3\u0089': "É",        # É
        '\u00c3\u0088': "È",        # È
        '\u00c3\u0082': "Â",        # Â
        '\u00c3\u0084': "Ä",        # Ä
        '\u00c3\u008b': "Ë",        # Ë
        '\u00c3\u008f': "Ï",        # Ï
        '\u00c3\u0094': "Ô",        # Ô
        '\u00c3\u0096': "Ö",        # Ö
        '\u00c3\u009c': "Ü",        # Ü
    }
    
    for old, new in replacements.items():
        text = text.replace(old, new)
    
    # 移除无效字符
    text = ''.join(char for char in text if char.isprintable() or char in '\t\n\r')
    
    return text

def extract_text_from_image(image_file):
    """
    从图片中提取文字（优化版）
    返回：提取的文本内容
    """
    if not image_file:
        return ""
    
    try:
        # 读取图片
        image = Image.open(image_file)
        
        # 图片预处理（默认按英文优化，因为错题主要是英文）
        processed_image = preprocess_image(image, is_english=True)
        
        # 优先使用PaddleOCR（对中英文识别效果更好）
        try:
            from paddleocr import PaddleOCR
            print("使用PaddleOCR进行识别...")
            
            # 将PIL Image转换为bytes
            img_byte_arr = io.BytesIO()
            processed_image.save(img_byte_arr, format='PNG')
            img_byte_arr = img_byte_arr.getvalue()
            
            # 初始化PaddleOCR，英文专用，优化参数
            ocr = PaddleOCR(
                use_angle_cls=True,  # 文字方向分类
                lang='en',          # 英文专用
                show_log=False,
                det_model_dir=None,
                rec_model_dir=None,
                cls_model_dir=None,
                # 优化识别参数
                det_db_thresh=0.2,     # 降低检测阈值，提高检出率
                det_db_box_thresh=0.4,  # 降低框阈值
                det_db_unclip_ratio=1.8, # 增大非裁剪比率
                # 识别参数优化
                rec_batch_num=1,        # 批量识别数量
                max_text_length=1000,   # 最大文本长度
            )
            
            # 执行OCR
            result = ocr.ocr(img_byte_arr, cls=True)
            
            if result and result[0]:
                # 提取文字，保持顺序
                extracted_text = '\n'.join([line[1][0] for line in result[0] if line])
                # 清理文本
                extracted_text = clean_text(extracted_text)
                print(f"PaddleOCR识别成功，提取到 {len(extracted_text)} 个字符")
                return extracted_text
        except Exception as e:
            print(f"PaddleOCR识别失败: {e}")
            import traceback
            traceback.print_exc()
        
        # 备选：使用EasyOCR
        try:
            import easyocr
            print("使用EasyOCR进行识别...")
            
            # 将PIL Image转换为bytes
            img_byte_arr = io.BytesIO()
            processed_image.save(img_byte_arr, format='PNG')
            img_byte_arr = img_byte_arr.getvalue()
            
            # 初始化EasyOCR（中英文）
            reader = easyocr.Reader(['ch_sim', 'en'], gpu=False)
            result = reader.readtext(img_byte_arr, detail=0, paragraph=True)
            extracted_text = '\n'.join(result)
            # 清理文本
            extracted_text = clean_text(extracted_text)
            print(f"EasyOCR识别成功，提取到 {len(extracted_text)} 个字符")
            return extracted_text
        except Exception as e:
            print(f"EasyOCR识别失败: {e}")
            import traceback
            traceback.print_exc()
        
        # 如果都不可用，返回提示
        return "⚠️ OCR功能暂不可用，请手动输入"
    
    except Exception as e:
        print(f"图片处理失败: {e}")
        import traceback
        traceback.print_exc()
        return ""

def parse_question_from_text(text):
    """
    从提取的文本中解析题目、选项等信息（优化版）
    返回：包含题目、选项的字典
    """
    result = {
        "question": "",
        "options": {"A": "", "B": "", "C": "", "D": ""},
        "article": ""
    }
    
    if not text:
        return result
    
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # 尝试识别选项（A. B. C. D. 或 A) B) 等格式）
    option_pattern = re.compile(r'^([A-D])[.\)\s\t]+(.+)$', re.IGNORECASE)
    
    # 收集选项
    options_found = []
    non_option_lines = []
    
    for line in lines:
        match = option_pattern.match(line)
        if match:
            opt_letter = match.group(1).upper()
            opt_text = match.group(2).strip()
            # 清理选项文本
            opt_text = clean_text(opt_text)
            options_found.append((opt_letter, opt_text))
        else:
            non_option_lines.append(line)
    
    # 填充选项
    for opt_letter, opt_text in options_found:
        if opt_letter in result["options"]:
            result["options"][opt_letter] = opt_text
    
    # 题目通常在选项之前
    if non_option_lines:
        # 尝试找到题目（通常以数字开头或包含问号）
        question_lines = []
        article_lines = []
        
        # 分离文章和题目
        for i, line in enumerate(non_option_lines):
            # 清理行文本
            cleaned_line = clean_text(line)
            
            # 如果这行后面跟着选项，可能是题目
            is_question = any(keyword in cleaned_line for keyword in ['?', 'What', 'Which', 'Why', 'How', 'According', 'According to', 'We can learn', 'The passage', 'The author', 'It can be inferred', 'The main idea', 'What does', 'What is', 'Which of the following', 'All of the following', 'The best title'])
            starts_with_number = re.match(r'^\d+[.\)]', cleaned_line)
            
            if is_question or starts_with_number:
                question_lines.append(cleaned_line)
            else:
                article_lines.append(cleaned_line)
        
        if question_lines:
            result["question"] = '\n'.join(question_lines)
        
        if article_lines:
            result["article"] = '\n'.join(article_lines)
    
    return result

def ocr_ui():
    """
    拍照识别UI组件（优化版）
    """
    st.markdown("<h3 style='margin-top: 0;'>📷 拍照/上传图片识别</h3>", unsafe_allow_html=True)
    
    # 使用说明
    st.info("""
    💡 **拍照建议：**
    - 确保光线充足，图片清晰
    - 尽量正对着题目拍摄
    - 只拍摄需要识别的题目区域
    - 对于英文题目，确保字母清晰可辨
    """)
    
    # 上传图片
    uploaded_file = st.file_uploader(
        "上传错题照片（支持PNG、JPG、JPEG）",
        type=['png', 'jpg', 'jpeg'],
        help="拍摄或上传包含错题的图片，AI会自动识别文字"
    )
    
    if uploaded_file is not None:
        # 显示上传的图片
        image = Image.open(uploaded_file)
        st.image(image, caption='上传的图片', use_container_width=True)
        
        # 识别按钮
        if st.button("🔍 开始识别文字", type="primary"):
            with st.spinner("正在识别图片中的文字...（第一次会稍慢，请耐心等待）"):
                # 提取文字
                extracted_text = extract_text_from_image(uploaded_file)
                
                if extracted_text and "⚠️" not in extracted_text:
                    st.success("✅ 文字识别成功！")
                    
                    # 显示识别结果
                    with st.expander("查看识别的完整文本", expanded=True):
                        st.text(extracted_text)
                    
                    # 解析题目信息
                    parsed = parse_question_from_text(extracted_text)
                    
                    # 显示解析结果预览
                    st.subheader("🤖 AI解析预览")
                    
                    # 提供手动编辑界面
                    st.markdown("### ✏️ 编辑识别结果")
                    
                    # 让用户手动编辑识别结果
                    edited_question = st.text_area("题目", value=parsed["question"], height=100)
                    edited_option_a = st.text_input("选项A", value=parsed["options"]["A"])
                    edited_option_b = st.text_input("选项B", value=parsed["options"]["B"])
                    edited_option_c = st.text_input("选项C", value=parsed["options"]["C"])
                    edited_option_d = st.text_input("选项D", value=parsed["options"]["D"])
                    edited_article = st.text_area("文章（如果有）", value=parsed["article"], height=150)
                    
                    # 更新解析结果
                    parsed["question"] = edited_question
                    parsed["options"]["A"] = edited_option_a
                    parsed["options"]["B"] = edited_option_b
                    parsed["options"]["C"] = edited_option_c
                    parsed["options"]["D"] = edited_option_d
                    parsed["article"] = edited_article
                    
                    # 显示JSON格式预览
                    st.subheader("📋 JSON格式预览")
                    
                    # 构建JSON数据
                    import time
                    json_data = {
                        "id": f"ocr_{int(time.time())}",
                        "article_summary": parsed["article"][:100] + "..." if parsed["article"] else "",
                        "full_article": parsed["article"],
                        "question": parsed["question"],
                        "options": parsed["options"],
                        "correct_answer": "",
                        "student_answer": "",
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
                    
                    # 显示JSON
                    json_str = json.dumps(json_data, ensure_ascii=False, indent=2)
                    with st.expander("查看JSON数据", expanded=True):
                        st.code(json_str, language="json")
                    
                    # 提供JSON编辑功能
                    st.markdown("### 📝 编辑JSON数据")
                    edited_json = st.text_area("JSON数据", value=json_str, height=300, help="可以直接编辑JSON数据，确保格式正确")
                    
                    try:
                        # 验证JSON格式
                        edited_json_data = json.loads(edited_json)
                        st.success("✅ JSON格式正确！")
                        
                        # 更新解析结果
                        parsed["question"] = edited_json_data.get("question", "")
                        parsed["options"] = edited_json_data.get("options", {"A": "", "B": "", "C": "", "D": ""})
                        parsed["article"] = edited_json_data.get("full_article", "")
                        
                    except json.JSONDecodeError as e:
                        st.error(f"❌ JSON格式错误: {e}")
                    
                    st.info("💡 请检查识别结果，如有错误请手动修改后再点击一键填充")
                    
                    return parsed
                else:
                    st.error(extracted_text or "❌ 识别失败，请手动输入")
    
    return None