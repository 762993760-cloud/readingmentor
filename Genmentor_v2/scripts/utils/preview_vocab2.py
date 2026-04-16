from docx import Document
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

docx_file = "2025版《高中英语课程标准》3100词++清单-2026届高考英语一轮复习专项.docx"

doc = Document(docx_file)

print("=" * 60)
print("词汇表内容预览（第10-200段）")
print("=" * 60)

for i, para in enumerate(doc.paragraphs[10:200]):
    text = para.text.strip()
    if text:
        print(f"{i+10:3d}: {text}")
