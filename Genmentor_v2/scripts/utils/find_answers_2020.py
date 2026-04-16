from docx import Document
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

docx_file = "（精校版）2020年全国卷Ⅱ英语高考试题文档版（含答案）.docx"

doc = Document(docx_file)

print("=" * 60)
print("2020年真题 - 查找答案部分")
print("=" * 60)

print(f"总段落数：{len(doc.paragraphs)}")

# 查找包含答案关键词的段落
for i, para in enumerate(doc.paragraphs):
    text = para.text.strip()
    if text and ("答案" in text or "21-25" in text or "21-30" in text or "A" in text and "B" in text and "C" in text and len(text) < 50):
        print(f"\n段落{i}: {text}")
        # 查看前后几个段落
        for j in range(max(0, i-5), min(len(doc.paragraphs), i+10)):
            if doc.paragraphs[j].text.strip():
                print(f"  段落{j}: {doc.paragraphs[j].text[:100]}")
