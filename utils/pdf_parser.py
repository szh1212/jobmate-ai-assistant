"""PDF 简历解析模块。"""

import fitz


def extract_text_from_pdf(uploaded_file) -> str:
    """从上传的 PDF 文件中提取纯文本。"""
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    pages = [page.get_text() for page in doc]
    doc.close()
    text = "\n".join(pages).strip()
    if not text:
        raise ValueError("未能从 PDF 中提取到文字，请确认文件不是扫描件或尝试粘贴文本。")
    return text
