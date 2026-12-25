import json
import zipfile

import numpy as np
import pandas as pd
from docx import Document
from docx.shared import Inches

from lib.docx_helpers import add_dataframe_table, add_captioned_image, json_safe


def test_add_dataframe_table_creates_table_with_header_and_data_rows():
    doc = Document()
    df = pd.DataFrame({"조건": ["congruent", "incongruent"], "평균": [14.05, 22.02]})

    add_dataframe_table(doc, df)

    assert len(doc.tables) == 1
    table = doc.tables[0]
    assert len(table.rows) == 3  # 헤더 1 + 데이터 2
    assert table.rows[0].cells[0].text == "조건"
    assert table.rows[0].cells[1].text == "평균"
    assert table.rows[1].cells[0].text == "congruent"
    assert table.rows[2].cells[1].text == "22.02"


def test_add_dataframe_table_uses_table_grid_style():
    doc = Document()
    df = pd.DataFrame({"a": [1]})

    add_dataframe_table(doc, df)

    assert doc.tables[0].style.name == "Table Grid"


def test_add_captioned_image_embeds_real_image_and_caption_text(tmp_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    image_path = tmp_path / "chart.png"
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3])
    fig.savefig(image_path)
    plt.close(fig)

    doc = Document()
    add_captioned_image(doc, str(image_path), "그림 1. 테스트 캡션")

    caption_texts = [p.text for p in doc.paragraphs]
    assert "그림 1. 테스트 캡션" in caption_texts

    saved_path = tmp_path / "out.docx"
    doc.save(str(saved_path))
    with zipfile.ZipFile(saved_path) as z:
        media_files = [n for n in z.namelist() if n.startswith("word/media/")]
        assert len(media_files) == 1


def test_add_captioned_image_respects_width_argument():
    doc = Document()
    add_captioned_image(doc, _tiny_png(), "캡션", width_inches=3.0)

    picture = doc.inline_shapes[0]
    assert abs(picture.width - Inches(3.0)) < Inches(0.01)


def test_json_safe_casts_numpy_int64_so_json_dumps_does_not_raise():
    value = np.int64(24)  # pandas .count()가 돌려주는 것과 같은 타입

    result = json_safe(value)

    assert result == 24
    json.dumps(result)  # TypeError 안 나야 통과


def test_json_safe_casts_numpy_bool_so_json_dumps_does_not_raise():
    value = np.bool_(True)

    result = json_safe(value)

    assert result is True
    json.dumps(result)


def test_json_safe_casts_values_inside_nested_dict_and_list():
    data = {"n": np.int64(24), "flags": [np.bool_(False), np.float64(1.5)]}

    result = json_safe(data)

    assert result == {"n": 24, "flags": [False, 1.5]}
    json.dumps(result)  # 전체 구조가 진짜 직렬화되는지 확인


def _tiny_png():
    """가짜 이미지 파일 하나를 만들어 경로를 돌려준다 (matplotlib 없이, 테스트 헬퍼용)."""
    import base64
    import tempfile

    # 1x1 투명 PNG의 base64 (표준 최소 PNG)
    data = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
    )
    f = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    f.write(data)
    f.close()
    return f.name
