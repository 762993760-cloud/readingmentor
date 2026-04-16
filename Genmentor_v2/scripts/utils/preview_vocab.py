from docx import Document
import json

docx_file = "2025版《高中英语课程标准》3100词++清单-2026届高考英语一轮复习专项.docx"

doc = Document(docx_file)

print("=" * 60)
print("词汇表文件结构预览")
print("=" * 60)
print(f"\n总段落数：{len(doc.paragraphs)}")
print(f"\n总表格数：{len(doc.tables)}")

print("\n" + "=" * 60)
print("前50个段落内容：")
print("=" * 60)
for i, para in enumerate(doc.paragraphs[:50]):
    if para.text.strip():
        print(f"{i:3d}: {para.text[:100]}")

if doc.tables:
    print("\n" + "=" * 60)
    print("表格内容预览（第一个表格）：")
    print("=" * 60)
    table = doc.tables[0]
    print(f"表格行数：{len(table.rows)}")
    print(f"表格列数：{len(table.columns)}")
    for i, row in enumerate(table.rows[:10]):
        row_text = [cell.text.strip() for cell in row.cells]
        print(f"行{i}: {row_text}")
