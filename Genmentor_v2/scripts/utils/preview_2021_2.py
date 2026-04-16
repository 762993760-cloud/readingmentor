from docx import Document
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

docx_file = "（网络收集版）2021年新高考全国Ⅱ卷英语高考真题文档版（含答案）.docx"

doc = Document(docx_file)

print("=" * 60)
print("2021年真题 - 后半部分")
print("=" * 60)

print("\n第200-360段：")
for i, para in enumerate(doc.paragraphs[200:360]):
    if para.text.strip():
        print(f"{i+200:3d}: {para.text[:120]}")
