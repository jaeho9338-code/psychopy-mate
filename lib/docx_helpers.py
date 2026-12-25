"""report-packager, proposal-writer가 공유하는 .docx 생성 헬퍼."""
import numpy as np
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches


def add_dataframe_table(doc, df):
    """DataFrame을 doc에 표로 추가한다. 컬럼명이 헤더 행이 된다."""
    table = doc.add_table(rows=1, cols=len(df.columns))
    table.style = "Table Grid"

    header_cells = table.rows[0].cells
    for i, col in enumerate(df.columns):
        header_cells[i].text = str(col)

    for _, row in df.iterrows():
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)

    return table


def add_captioned_image(doc, image_path, caption, width_inches=5.0):
    """이미지를 삽입하고 그 아래에 캡션 문단을 붙인다."""
    doc.add_picture(image_path, width=Inches(width_inches))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    caption_paragraph = doc.add_paragraph(caption)
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return caption_paragraph


def json_safe(value):
    """numpy/pandas 스칼라를 JSON 직렬화 가능한 파이썬 기본 타입으로 바꾼다.
    dict/list는 재귀적으로 안의 값까지 바꾼다."""
    if isinstance(value, dict):
        return {k: json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    return value
