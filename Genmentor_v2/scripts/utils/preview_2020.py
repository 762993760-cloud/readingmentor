from docx import Document
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

docx_file = "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx"

doc = Document(docx_file)

print("=" * 60)
print("2020年真题文件预览")
print("=" * 60)
print(f"\n总段落数：{len(doc.paragraphs)}")
print(f"总表格数：{len(doc.tables)}")

print("\n前100个段落：")
for i, para in enumerate(doc.paragraphs[:100]):
    if para.text.strip():
        print(f"{i:3d}: {para.text[:120]}")
