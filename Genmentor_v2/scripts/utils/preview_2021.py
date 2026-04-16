from docx import Document
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

docx_file = "（网络收集版）2021年新高考全国Ⅱ卷英语高考真题文档版（含答案）.docx"

doc = Document(docx_file)

print("=" * 60)
print("2021年真题预览")
print("=" * 60)
print(f"总段落数：{len(doc.paragraphs)}")

# 查找答案部分
print("\n查找答案部分...")
for i, para in enumerate(doc.paragraphs):
    text = para.text.strip()
    if "答案" in text or "21-25" in text or "参考答案" in text:
        print(f"\n段落{i}: {text}")
        for j in range(max(0, i-3), min(len(doc.paragraphs), i+20)):
            if doc.paragraphs[j].text.strip():
                print(f"  段落{j}: {doc.paragraphs[j].text[:100]}")
