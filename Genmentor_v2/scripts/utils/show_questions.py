from docx import Document
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

docx_file = "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx"

doc = Document(docx_file)

paragraphs = [para.text for para in doc.paragraphs]

print("=" * 60)
print("2020年真题 - 题目和选项位置分析")
print("=" * 60)

# 查找所有题目
for i, text in enumerate(paragraphs):
    if text.strip().startswith(('21.', '22.', '23.', '24.', '25.', '26.', '27.', '28.', '29.', '30.', '31.', '32.', '33.', '34.', '35.')):
        print(f"\n段落 {i}: {text[:80]}")
        # 显示接下来的5行
        for j in range(1, 6):
            if i + j < len(paragraphs):
                print(f"  +{j}: {paragraphs[i+j][:80]}")
