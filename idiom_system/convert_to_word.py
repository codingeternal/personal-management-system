#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF转Word工具
将5年国考5年省考成语.pdf转换为Word文档
"""

from pathlib import Path
import subprocess
import sys

def install_package(package):
    """安装依赖包"""
    subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])

def convert_pdf_to_word():
    """转换PDF为Word"""
    try:
        from docx import Document
        from docx.shared import Pt, Inches
        from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
        from idioms_data import VALID_IDIOMS

        # 创建Word文档
        doc = Document()

        # 设置标题
        title = doc.add_heading('5年国考5年省考成语大全', 0)
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        # 添加说明
        intro = doc.add_paragraph()
        intro.add_run('本资料收集了5年国家公务员考试的成语题目，共').italic = False
        intro.add_run(f'{len(VALID_IDIOMS)}个').bold = True
        intro.add_run('常见成语，每个成语包含释义和例句，适合备考学习。')

        doc.add_paragraph()  # 空行

        # 添加每个成语
        for idiom in VALID_IDIOMS:
            # 成语标题
            p = doc.add_paragraph()
            p.add_run(f'{idiom["id"]}. {idiom["word"]}').bold = True

            # 释义
            p = doc.add_paragraph()
            p.add_run('释义：').bold = True
            p.add_run(idiom["definition"])

            # 例句
            p = doc.add_paragraph()
            p.add_run('例句：').bold = True
            p.add_run(idiom["example"])

            doc.add_paragraph()  # 空行

        # 保存文档
        output_path = Path(__file__).parent / "5年国考5年省考成语.docx"
        doc.save(str(output_path))
        print(f"[OK] Word document: {output_path}")
        return output_path

    except ImportError:
        if "python-docx" not in str(sys.modules):
            print("正在安装 python-docx...")
            install_package("python-docx")
            convert_pdf_to_word()
        else:
            raise

if __name__ == "__main__":
    convert_pdf_to_word()
