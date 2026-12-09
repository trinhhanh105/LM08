"""
LM08 Seminar Presentation Builder (19 Slides <= 20 Slides limit)
Generates `slides/LM08_Seminar_Spatial_KGQA.pptx` (16:9 widescreen) + `slides/speaker_notes.md`
matching all 9 required sections in `LM-code_requirements.pdf` Part II.
"""

from __future__ import annotations

import pathlib
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# Palette (matching slides/figures/*.png)
C_NAVY = RGBColor(0x0F, 0x2A, 0x47)
C_NAVY_DARK = RGBColor(0x09, 0x1C, 0x32)
C_TEAL = RGBColor(0x0E, 0x7C, 0x7B)
C_BLUE = RGBColor(0x25, 0x63, 0xEB)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)
C_CORAL = RGBColor(0xDC, 0x26, 0x26)
C_PURPLE = RGBColor(0x7C, 0x3A, 0xED)
C_GREEN = RGBColor(0x15, 0x80, 0x3D)
C_SLATE = RGBColor(0x47, 0x55, 0x69)
C_TEXT = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)
C_TEAL_BG = RGBColor(0xF0, 0xFD, 0xFA)
C_AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
C_RED_BG = RGBColor(0xFE, 0xF2, 0xF2)
C_GREEN_BG = RGBColor(0xEC, 0xFD, 0xF5)
C_PURPLE_BG = RGBColor(0xF5, 0xF3, 0xFF)

FONT_MAIN = "Segoe UI"
TOTAL_SLIDES = 19
FIG_DIR = pathlib.Path("slides/figures")
OUT_PPTX = pathlib.Path("slides/LM08_Seminar_Spatial_KGQA.pptx")
OUT_NOTES = pathlib.Path("slides/speaker_notes.md")

SPEAKER_NOTES_LOG: list[tuple[int, str, str, str]] = []


def set_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color: RGBColor, line_color: RGBColor | None = None, line_pt: float = 1.0, rounded: bool = False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if line_color is not None:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_pt)
    else:
        shp.line.fill.background()
    if rounded and hasattr(shp, "adjustments") and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.06
    return shp


def add_text_box(
    slide, x, y, w, h, text: str,
    font_size: float = 14, bold: bool = False, italic: bool = False,
    color: RGBColor = C_TEXT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP,
    line_spacing: float = 1.2,
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = FONT_MAIN
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tb


def add_bullets(
    slide, x, y, w, h, items: list[tuple[str, str] | str],
    font_size: float = 13.5, color: RGBColor = C_TEXT,
    bullet_char: str = "• ", space_after: float = 6, line_spacing: float = 1.2,
):
    """items can be plain strings or (bold_prefix, rest_text) tuples."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if isinstance(item, tuple):
            prefix, rest = item
            r0 = p.add_run()
            r0.text = bullet_char + prefix
            r0.font.name = FONT_MAIN
            r0.font.size = Pt(font_size)
            r0.font.bold = True
            r0.font.color.rgb = C_NAVY
            r1 = p.add_run()
            r1.text = rest
            r1.font.name = FONT_MAIN
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = bullet_char + item
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
    return tb


def add_card(
    slide, x, y, w, h, title: str, items: list[tuple[str, str] | str],
    accent: RGBColor = C_NAVY, bg_color: RGBColor = C_WHITE,
    title_size: float = 14.5, body_size: float = 12.5, space_after: float = 5,
):
    add_rect(slide, x, y, w, h, bg_color, line_color=C_BORDER, line_pt=1.0, rounded=True)
    # Top colored header strip
    add_rect(slide, x, y, w, 0.42, accent, rounded=False)
    add_text_box(slide, x + 0.12, y + 0.04, w - 0.24, 0.34, title, font_size=title_size, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)
    add_bullets(slide, x + 0.12, y + 0.48, w - 0.24, h - 0.56, items, font_size=body_size, space_after=space_after)


def add_styled_table(
    slide, x, y, w, h, headers: list[str], rows: list[list[str]],
    col_widths: list[float] | None = None, font_size: float = 11.2,
    header_bg: RGBColor = C_NAVY, highlight_last_row: bool = False,
):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)

    # Header row
    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_MAIN
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    # Data rows
    for r_idx, row in enumerate(rows):
        is_last = highlight_last_row and (r_idx == len(rows) - 1)
        row_bg = C_TEAL_BG if is_last else (C_WHITE if r_idx % 2 == 0 else C_BG)
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = row_bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            p.line_spacing = 1.12
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size)
            r.font.bold = (c_idx == 0) or is_last
            r.font.color.rgb = C_NAVY if (c_idx == 0 or is_last) else C_TEXT
    return tbl_shape


def add_header_footer(slide, slide_num: int, section_tag: str, title: str, speaker: str, note: str) -> None:
    set_bg(slide, C_BG)
    # Top subtle accent bar
    add_rect(slide, 0, 0, 13.333, 0.08, C_NAVY)
    add_rect(slide, 0, 0, 3.6, 0.08, C_TEAL)

    # Section pill badge
    pill = add_rect(slide, 0.55, 0.24, 3.35, 0.30, C_TEAL_BG, line_color=C_TEAL, line_pt=0.8, rounded=True)
    _ = pill
    add_text_box(slide, 0.62, 0.24, 3.22, 0.30, section_tag, font_size=10.5, bold=True, color=C_TEAL, valign=MSO_ANCHOR.MIDDLE)

    # Slide title
    add_text_box(slide, 0.55, 0.58, 12.2, 0.56, title, font_size=22.5, bold=True, color=C_NAVY)

    # Thin divider line
    add_rect(slide, 0.55, 1.16, 12.23, 0.018, C_BORDER)

    # Footer
    add_rect(slide, 0.55, 7.08, 12.23, 0.012, C_BORDER)
    add_text_box(slide, 0.55, 7.12, 8.5, 0.28, "LM08 • Research on Question Answering Methods over Spatial Knowledge Graphs", font_size=9.5, color=C_MUTED)
    add_text_box(slide, 10.6, 7.12, 2.18, 0.28, f"Slide {slide_num} / {TOTAL_SLIDES}", font_size=9.5, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)

    # PowerPoint speaker notes
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = f"[{speaker}]\n{note}"
    SPEAKER_NOTES_LOG.append((slide_num, title, speaker, note))


def add_picture_fit(slide, img_path: pathlib.Path, x: float, y: float, max_w: float, max_h: float):
    """Insert image maintaining aspect ratio, centered inside (x, y, max_w, max_h)."""
    from PIL import Image
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    if max_w / max_h > ratio:
        h = max_h
        w = h * ratio
    else:
        w = max_w
        h = w / ratio
    px = x + (max_w - w) / 2.0
    py = y + (max_h - h) / 2.0
    return slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(w), height=Inches(h))


def build_deck() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_NAVY)
    # Decorative geometric accent stripes on right
    add_rect(s1, 0, 0, 0.28, 7.5, C_TEAL)
    add_rect(s1, 9.55, 0, 3.783, 7.5, C_NAVY_DARK)
    add_rect(s1, 9.55, 0, 0.06, 7.5, C_AMBER)

    # Badge
    add_rect(s1, 0.85, 0.85, 4.15, 0.42, C_TEAL, rounded=True)
    add_text_box(s1, 0.95, 0.85, 3.95, 0.42, "SEMINAR ĐỒ ÁN CUỐI KỲ NLP  •  MÃ ĐỀ TÀI: LM08", font_size=11.5, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)

    # Main Title
    add_text_box(
        s1, 0.85, 1.55, 8.35, 2.1,
        "Research on Question Answering\nMethods over Spatial Knowledge Graphs",
        font_size=34, bold=True, color=C_WHITE, line_spacing=1.18,
    )
    add_text_box(
        s1, 0.85, 3.70, 8.2, 0.85,
        "Nghiên cứu các phương pháp Hỏi đáp trên Đồ thị Tri thức Không gian\n(Định hướng Geospatial KGQA: GS-QA & Mở rộng Dữ liệu TP. Hồ Chí Minh)",
        font_size=15.5, color=RGBColor(0xCB, 0xD5, 0xE1), line_spacing=1.35,
    )

    # Members box
    add_rect(s1, 0.85, 4.95, 8.1, 1.55, C_NAVY_DARK, line_color=C_TEAL, line_pt=1.2, rounded=True)
    add_text_box(s1, 1.1, 5.08, 7.6, 0.35, "NHÓM THỰC HIỆN (2 THÀNH VIÊN)", font_size=11, bold=True, color=C_AMBER)
    add_text_box(
        s1, 1.1, 5.45, 7.6, 0.95,
        "• Trịnh Hạnh  —  MSSV: 21127040\n• Nguyễn Thanh Nguyên  —  MSSV: 24127468",
        font_size=15, bold=True, color=C_WHITE, line_spacing=1.45,
    )

    # Right sidebar highlights
    add_text_box(s1, 9.9, 1.2, 3.1, 0.4, "TỔNG QUAN SEMINAR", font_size=12, bold=True, color=C_AMBER)
    highlights = [
        ("Trục chính đã chốt", "Geospatial KGQA\n(OSM + Wikidata + Wikipedia)"),
        ("Tài liệu tham khảo", "GS-QA (arXiv 2026)\nSPARTQA (NAACL 2021)"),
        ("Đóng góp Việt Nam", "VN-SpatialKGQA v1.1\nTP.HCM (127 thực thể, 232 QA)"),
        ("Ràng buộc triển khai", "100% tài nguyên miễn phí\nPython + Free LLM APIs"),
    ]
    for idx, (k, v) in enumerate(highlights):
        yy = 1.85 + idx * 1.25
        add_rect(s1, 9.9, yy, 3.05, 1.05, C_NAVY, line_color=RGBColor(0x33, 0x41, 0x55), line_pt=0.9, rounded=True)
        add_text_box(s1, 10.05, yy + 0.08, 2.75, 0.28, k, font_size=10.5, bold=True, color=C_TEAL)
        add_text_box(s1, 10.05, yy + 0.36, 2.75, 0.62, v, font_size=11.5, color=C_WHITE, line_spacing=1.2)

    s1.notes_slide.notes_text_frame.text = "[Thành viên A]\nXin chào thầy/cô và các bạn. Hôm nay nhóm LM08 (Trịnh Hạnh và Nguyễn Thanh Nguyên) xin trình bày seminar về chủ đề: Nghiên cứu các phương pháp Hỏi đáp trên Đồ thị Tri thức Không gian (Spatial KGQA), với trọng tâm là hướng địa không gian kết hợp dữ liệu thực tế TP. Hồ Chí Minh."
    SPEAKER_NOTES_LOG.append((1, "Trang tiêu đề — LM08", "Thành viên A", "Giới thiệu tên đề tài LM08, 2 thành viên và 4 điểm nhấn chính của seminar: chốt trục Geospatial KGQA, 2 tài liệu tham khảo chính, đóng góp dữ liệu TP.HCM và thiết kế chạy trên 100% tài nguyên miễn phí."))

    # =========================================================================
    # SLIDE 2: GIỚI THIỆU & ĐỘNG LỰC (1/2)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header_footer(
        s2, 2, "01 • GIỚI THIỆU & ĐỘNG LỰC",
        "Bối cảnh: Vì sao LLM gặp khó khăn với Câu hỏi Không gian?",
        "Thành viên A",
        "Nhấn mạnh 3 con số thực tế từ GS-QA (2026): hỏi trực tiếp LLM sai số khoảng cách/diện tích lên tới 88-98%, Text-to-SQL lỗi gần 50% trên model 14B, và F1 câu hỏi đa nguồn chỉ 0.15. Do đó cần gắn LLM với Spatial Knowledge Graph và bộ tính hình học.",
    )

    # 3 KPI cards
    kpis = [
        ("88% – 98%", "Sai số tương đối (RelErr) của GPT-4o Direct trên khoảng cách, diện tích, chiều dài (GS-QA, 2026)", C_CORAL, C_RED_BG),
        ("49.7% lỗi", "Tỷ lệ SQL thất bại trên model 14B (Ministral-3) do ảo giác cột & hàm PostGIS (GS-QA, 2026)", C_AMBER, C_AMBER_BG),
        ("F1 = 0.15", "Điểm cao nhất (Sonnet 4.6 Text2SQL) trên câu hỏi đa nguồn OSM + Wikipedia T7 (GS-QA, 2026)", C_PURPLE, C_PURPLE_BG),
    ]
    for i, (num, desc, col, bgc) in enumerate(kpis):
        xx = 0.55 + i * 4.18
        add_rect(s2, xx, 1.34, 3.88, 1.48, bgc, line_color=col, line_pt=1.3, rounded=True)
        add_text_box(s2, xx + 0.15, 1.42, 3.58, 0.52, num, font_size=27, bold=True, color=col)
        add_text_box(s2, xx + 0.15, 1.98, 3.58, 0.78, desc, font_size=11.0, color=C_TEXT, line_spacing=1.2)

    add_text_box(
        s2, 0.55, 2.86, 12.23, 0.24,
        "Nguồn số liệu: Saeedan et al., GS-QA (arXiv:2605.22811v1, 2026) — parsed_eval_by_output_type.csv, name_parsed_scores.csv & sql_error_summary.csv.",
        font_size=9.2, italic=True, color=C_MUTED,
    )

    # 2 comparison columns below
    add_card(
        s2, 0.55, 3.18, 5.95, 3.68,
        "Hạn chế của LLM & Tìm kiếm truyền thống",
        [
            ("Ảo giác không gian (Spatial Hallucination): ", "LLM không lưu tọa độ chính xác; dễ đoán sai khoảng cách, hướng Đông/Tây hay quan hệ nằm trong quận/huyện."),
            ("Dữ liệu phân mảnh: ", "Hình học bản đồ (OpenStreetMap) tách rời khỏi tri thức sự kiện (Wikipedia / Wikidata)."),
            ("Rào cản truy vấn: ", "Người dùng phổ thông không thể tự viết truy vấn PostGIS SQL hay GeoSPARQL phức tạp."),
            ("Thiếu dữ liệu tiếng Việt: ", "Hầu hết benchmark hiện tại (GS-QA, GeoQuestions1089) chỉ có tiếng Anh tại Mỹ/châu Âu."),
        ],
        accent=C_CORAL, bg_color=C_WHITE, body_size=12.2, space_after=8,
    )

    add_card(
        s2, 6.83, 3.18, 5.95, 3.68,
        "Giải pháp: Hỏi đáp trên Đồ thị Tri thức Không gian (Spatial KGQA)",
        [
            ("Hợp nhất cấu trúc: ", "Biểu diễn địa điểm kèm hình học chuẩn (Point, Line, Polygon), quan hệ không gian và thuộc tính Wikipedia/Wikidata."),
            ("Ví dụ thực tế: ", "“Bảo tàng gần Nhà thờ Đức Bà Sài Gòn nhất được thành lập năm nào?”"),
            ("Suy luận có căn cứ: ", "Bước 1 (Không gian): tìm bảo tàng gần nhất bằng tọa độ → Bảo tàng Chứng tích Chiến tranh (0.75 km)."),
            ("Kết hợp ngữ nghĩa: ", "Bước 2 (Tri thức): tra Wikidata (Q703871) → năm thành lập 1975 (chính xác, không ảo giác)."),
        ],
        accent=C_TEAL, bg_color=C_TEAL_BG, body_size=12.2, space_after=8,
    )

    # =========================================================================
    # SLIDE 3: ỨNG DỤNG THỰC TẾ (2/2)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header_footer(
        s3, 3, "01 • GIỚI THIỆU & ĐỘNG LỰC",
        "Các Ứng dụng Thực tế của Spatial KGQA",
        "Thành viên A",
        "Trình bày 4 nhóm ứng dụng đời thực giúp người nghe thấy rõ giá trị thực tiễn của bài toán, đặc biệt khi gắn với dữ liệu đô thị Việt Nam như TP. Hồ Chí Minh.",
    )

    apps = [
        (0.55, 1.45, C_TEAL, "1. Trợ lý Bản đồ & Du lịch Thông minh", [
            ("Truy vấn đa điều kiện: ", "Kết hợp khoảng cách, phương hướng và giá trị lịch sử/văn hóa."),
            ("Ví dụ: ", "“Liệt kê các địa danh xây dựng trước năm 1950 trong bán kính 2 km quanh Chợ Bến Thành.”"),
            ("Giá trị: ", "Vượt xa tìm kiếm từ khóa đơn thuần trên bản đồ truyền thống."),
        ]),
        (6.83, 1.45, C_BLUE, "2. Đô thị Thông minh & Quy hoạch Hạ tầng", [
            ("Phân tích mật độ theo vùng: ", "Thống kê bệnh viện, trường học, công viên bên trong từng quận/phường."),
            ("Ví dụ: ", "“Có bao nhiêu bệnh viện nằm bên trong Quận 1? Quận nào có diện tích lớn nhất?”"),
            ("Giá trị: ", "Hỗ trợ ra quyết định quy hoạch bằng ngôn ngữ tự nhiên không cần chuyên gia GIS."),
        ]),
        (0.55, 4.25, C_AMBER, "3. Ứng phó Thiên tai, Y tế & Logistics", [
            ("Phản ứng nhanh theo không gian: ", "Tìm cơ sở y tế gần nhất dọc hướng di chuyển (towards) hoặc vùng giao cắt kênh/sông."),
            ("Ví dụ: ", "“Khi đi từ Landmark 81 hướng về Bảo tàng TP.HCM, bệnh viện nào gần nhất?”"),
            ("Giá trị: ", "Đòi hỏi độ chính xác hình học cao — không chấp nhận sai số ước đoán của LLM."),
        ]),
        (6.83, 4.25, C_PURPLE, "4. Hỏi đáp Tri thức Địa lý Tiếng Việt", [
            ("Bản địa hóa NLP: ", "Xử lý tên địa danh tiếng Việt có dấu/không dấu, tên tắt (BV, ĐH, TP.HCM, Sài Gòn)."),
            ("Ví dụ: ", "Tích hợp OpenStreetMap + Wikipedia tiếng Việt phục vụ giáo dục & tra cứu hành chính."),
            ("Giá trị: ", "Góp phần thu hẹp khoảng trống benchmark tiếng Việt trong lĩnh vực GeoQA."),
        ]),
    ]
    for xx, yy, col, ttl, its in apps:
        add_card(s3, xx, yy, 5.95, 2.55, ttl, its, accent=col, bg_color=C_WHITE, body_size=12.2, space_after=6)

    # =========================================================================
    # SLIDE 4: MÔ TẢ BÀI TOÁN (1/2 — Độc lập với phương pháp)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header_footer(
        s4, 4, "02 • MÔ TẢ BÀI TOÁN",
        "Phát biểu Bài toán, Phạm vi & Đặc tả Input / Output",
        "Thành viên A",
        "Slide này trình bày bài toán hoàn toàn độc lập với phương pháp giải quyết: định nghĩa hình thức Spatial KG G=(V, E, A, M), ranh giới trong/ngoài phạm vi và đặc tả rõ Input/Output gồm 5 kiểu đầu ra.",
    )

    # Formula banner
    add_rect(s4, 0.55, 1.32, 12.23, 1.12, C_BLUE_BG, line_color=C_BLUE, line_pt=1.2, rounded=True)
    add_text_box(
        s4, 0.75, 1.38, 11.85, 0.34,
        "Phát biểu bài toán:  Cho Spatial Knowledge Graph  G = (V, E, A, M)  và câu hỏi ngôn ngữ tự nhiên  q  →  trả về đáp án chính xác  a.",
        font_size=13.8, bold=True, color=C_NAVY,
    )
    add_text_box(
        s4, 0.75, 1.74, 11.85, 0.64,
        "• V: Thực thể địa lý (POI, Quận, Đường, Sông)   • A: Thuộc tính ngữ nghĩa (tên, bí danh, năm thành lập, Wikipedia)\n"
        "• M: Hình học WGS84 (Point, LineString, Polygon)   • E: Cạnh quan hệ không gian (within, intersects, near, bearing) & ngữ nghĩa",
        font_size=11.8, color=C_TEXT, line_spacing=1.3,
    )

    # Scope In vs Out
    add_card(
        s4, 0.55, 2.62, 6.25, 4.25,
        "Phạm vi Bài toán (Scope)",
        [
            ("TRONG PHẠM VI (6 nhóm truy vấn chính):", ""),
            ("1. Khoảng cách & Lân cận: ", "Nearest neighbor (kNN), phạm vi bán kính (range), tính khoảng cách km."),
            ("2. Phương hướng & Towards: ", "8 hướng chính (Bắc/Nam/Đông/Tây...), góc phương vị (°), lọc hướng di chuyển."),
            ("3. Quan hệ tô-pô: ", "POI nằm trong Quận (within), sông/đường đi qua Quận (intersects)."),
            ("4. Tổng hợp hình học: ", "Đếm (count), diện tích lớn nhất/tổng (km²), chiều dài lớn nhất/tổng (km)."),
            ("5. Đa nguồn (Multi-source): ", "Kết hợp hình học OSM + thuộc tính sự kiện Wikidata/Wikipedia."),
            ("NGOÀI PHẠM VI: ", "Dẫn đường giao thông real-time, không gian 3D, hỏi đáp trên ảnh/video, fine-tune LLM từ đầu."),
        ],
        accent=C_NAVY, bg_color=C_WHITE, body_size=11.6, space_after=5,
    )

    # Input / Output table
    add_text_box(s4, 7.05, 2.62, 5.7, 0.35, "Đặc tả Đầu vào (Input) & Đầu ra (Output)", font_size=14, bold=True, color=C_NAVY)
    add_styled_table(
        s4, 7.05, 3.02, 5.73, 3.85,
        headers=["Thành phần", "Đặc tả chi tiết & Ràng buộc"],
        rows=[
            ["Input:\nCâu hỏi q", "Ngôn ngữ tự nhiên tiếng Anh (GS-QA) hoặc tiếng Việt (VN-SpatialKGQA), có thể chứa tên tắt/không dấu."],
            ["Input:\nSpatial KG G", "Đồ thị JSON gồm tập thực thể đa hình học (Point / Line / Polygon), cạnh không gian & đoạn ngữ nghĩa Wikipedia."],
            ["Output (5 kiểu)", "1) Tên / danh sách thực thể (name)\n2) Tọa độ / vị trí (loc)\n3) Giá trị số: km, km², số lượng\n4) Phương hướng: 8 hướng / góc (°)\n5) Thuộc tính đa nguồn (VD: năm 1975)"],
            ["Ràng buộc", "Câu trả lời phải có căn cứ từ G (giảm ảo giác), tính toán hình học chuẩn xác theo WGS84."],
        ],
        col_widths=[1.55, 4.18], font_size=11.0, header_bg=C_TEAL,
    )

    # =========================================================================
    # SLIDE 5: SƠ ĐỒ & VÍ DỤ MINH HỌA TRỰC QUAN (2/2)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_header_footer(
        s5, 5, "02 • MÔ TẢ BÀI TOÁN",
        "Minh họa Trực quan: Từ Bản đồ TP.HCM đến Spatial KG & Input/Output",
        "Thành viên A",
        "Giới thiệu trực tiếp bản đồ Spatial KG thật nhóm đã xây dựng cho TP.HCM (13 quận, 19 tuyến sông/đường, 95 POI) và phóng to trung tâm Quận 1 với 2 ví dụ Input→Output cụ thể: một câu phương hướng + bán kính và một câu đa nguồn kết hợp năm thành lập.",
    )

    # Embed real HCMC Spatial KG map figure
    add_picture_fit(s5, FIG_DIR / "fig1_hcmc_spatial_kg_map.png", 0.45, 1.24, 12.43, 4.35)

    # Two real Input -> Output example boxes at bottom
    add_rect(s5, 0.55, 5.68, 6.02, 1.28, C_GREEN_BG, line_color=C_GREEN, line_pt=1.2, rounded=True)
    add_text_box(s5, 0.70, 5.74, 5.75, 0.28, "Ví dụ 1 — Phương hướng + Bán kính (range:direction+name)", font_size=11, bold=True, color=C_GREEN)
    add_text_box(
        s5, 0.70, 6.02, 5.75, 0.88,
        "Input: “Công viên nào trong bán kính 3 km về phía Đông Bắc của Dinh Độc Lập?”\n"
        "Output: Thảo Cầm Viên Sài Gòn   (Khoảng cách: 1.70 km • Góc phương vị: 45.2°)",
        font_size=11.2, color=C_TEXT, line_spacing=1.25,
    )

    add_rect(s5, 6.76, 5.68, 6.02, 1.28, C_PURPLE_BG, line_color=C_PURPLE, line_pt=1.2, rounded=True)
    add_text_box(s5, 6.91, 5.74, 5.75, 0.28, "Ví dụ 2 — Suy luận Đa nguồn (knn+name+multi_source1)", font_size=11, bold=True, color=C_PURPLE)
    add_text_box(
        s5, 6.91, 6.02, 5.75, 0.88,
        "Input: “Bảo tàng gần Nhà thờ Đức Bà Sài Gòn nhất được thành lập năm nào?”\n"
        "Output: 1975   (Bảo tàng Chứng tích Chiến tranh — 0.75 km • Wikidata Q703871)",
        font_size=11.2, color=C_TEXT, line_spacing=1.25,
    )

    # =========================================================================
    # SLIDE 6: CÁC HƯỚNG TIẾP CẬN LIÊN QUAN (1/3)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_header_footer(
        s6, 6, "03 • CÁC HƯỚNG TIẾP CẬN LIÊN QUAN",
        "Bức tranh 3 Hướng Tiếp cận Chính trong Spatial QA",
        "Thành viên B",
        "Giải thích rõ 3 nhánh nghiên cứu lớn trong Spatial QA. Nhấn mạnh nhóm chốt Hướng 1 (Geospatial KGQA) làm trục chính, đồng thời bảo lưu Hướng 2 (SPARTQA) và Hướng 3 (GeoSPARQL) để đối chiếu học thuật và dự phòng chuyển hướng sau Seminar nếu cần.",
    )

    # 3 vertical cards
    add_card(
        s6, 0.55, 1.40, 3.92, 5.42,
        "Hướng 1: Geospatial KGQA ★ (Trục chính)",
        [
            ("Đại diện: ", "GS-QA (arXiv 2026), WorldKG."),
            ("Biểu diễn: ", "Đồ thị / CSDL địa không gian (OpenStreetMap + Wikipedia/Wikidata) có Point, Line, Polygon."),
            ("Cơ chế: ", "LLM kết hợp RAG, Text-to-SQL hoặc công cụ tính toán hình học."),
            ("Ưu điểm: ", "Thực tế cao, hỗ trợ đa nguồn, dễ mở rộng dữ liệu Việt Nam và chạy trên API miễn phí."),
            ("Hạn chế: ", "LLM hay ảo giác tọa độ/cú pháp SQL; phụ thuộc chất lượng dữ liệu OSM."),
            ("Vai trò LM08: ", "ĐÃ CHỐT làm trục chính cho thực nghiệm cuối kỳ."),
        ],
        accent=C_TEAL, bg_color=C_TEAL_BG, body_size=11.8, space_after=7,
    )

    add_card(
        s6, 4.71, 1.40, 3.92, 5.42,
        "Hướng 2: Textual Spatial Reasoning",
        [
            ("Đại diện: ", "SPARTQA (Mirzaee et al., NAACL 2021)."),
            ("Biểu diễn: ", "Đoạn văn bản mô tả cảnh + quan hệ định tính (trái/phải, trên/dưới, RCC-8)."),
            ("Cơ chế: ", "Tiền huấn luyện / fine-tune LM (BERT, ALBERT, XLNet) bằng distant supervision."),
            ("Ưu điểm: ", "Kiểm soát tốt suy luận logic đa bước; dữ liệu sinh tự động quy mô lớn (~53k câu)."),
            ("Hạn chế: ", "Không có tọa độ/bản đồ thực tế; kém tự nhiên khi bản địa hóa tiếng Việt."),
            ("Vai trò LM08: ", "Bảo lưu để đối chiếu Related Work & dự phòng nếu chuyển hướng NLP thuần."),
        ],
        accent=C_NAVY, bg_color=C_WHITE, body_size=11.8, space_after=7,
    )

    add_card(
        s6, 8.87, 1.40, 3.92, 5.42,
        "Hướng 3: Semantic Web / GeoSPARQL",
        [
            ("Đại diện: ", "YAGO2geo, GeoQA2, GeoQuestions1089 (ISWC)."),
            ("Biểu diễn: ", "RDF Triple Store lưu hình học WKT theo chuẩn OGC GeoSPARQL."),
            ("Cơ chế: ", "Semantic Parsing: NER + liên kết thực thể + dịch sang GeoSPARQL theo template."),
            ("Ưu điểm: ", "Chuẩn hóa ngữ nghĩa chặt chẽ; truy vấn tô-pô chính xác; tối ưu hóa tiền tính toán."),
            ("Hạn chế: ", "Hạ tầng nặng (GraphDB/Fuseki), cứng nhắc với câu hỏi tự nhiên, phủ dữ liệu VN yếu."),
            ("Vai trò LM08: ", "Kế thừa mô hình khái niệm Spatial KG; dự phòng nếu cần chuẩn RDF."),
        ],
        accent=C_BLUE, bg_color=C_WHITE, body_size=11.8, space_after=7,
    )

    # =========================================================================
    # SLIDE 7: PHÂN TÍCH 2 TÀI LIỆU THAM KHẢO CHÍNH (2/3)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_header_footer(
        s7, 7, "03 • CÁC HƯỚNG TIẾP CẬN LIÊN QUAN",
        "Phân tích Thực chứng: GS-QA (2026) vs. SPARTQA (NAACL 2021)",
        "Thành viên B",
        "Đưa ra bằng chứng định lượng thật trích trực tiếp từ mã nguồn MajidSas/GS-QA: Direct & RAG chỉ đạt F1~0.20; Text-to-SQL lỗi tới 49.7% trên Ministral-14B (728 lỗi cột + 227 lỗi hàm PostGIS) và sụp đổ ở T7 đa nguồn (0.15) và T10 towards (0.27).",
    )

    # Concise top strip summarizing both papers
    add_rect(s7, 0.55, 1.26, 6.02, 1.18, C_TEAL_BG, line_color=C_TEAL, line_pt=1.0, rounded=True)
    add_text_box(s7, 0.68, 1.30, 5.8, 0.28, "GS-QA (Saeedan et al., arXiv 2026) — Tài liệu nền tảng", font_size=11.5, bold=True, color=C_TEAL)
    add_text_box(
        s7, 0.68, 1.58, 5.8, 0.80,
        "• 2.800 câu hỏi / 28 templates trên OSM Mỹ + Wikipedia; 9 baselines LLM.\n"
        "• Kết hợp độ đo QA văn bản (F1) với sai số khoảng cách, góc & tỷ lệ lỗi SQL.",
        font_size=10.8, color=C_TEXT, line_spacing=1.22,
    )

    add_rect(s7, 6.76, 1.26, 6.02, 1.18, C_WHITE, line_color=C_NAVY, line_pt=1.0, rounded=True)
    add_text_box(s7, 6.89, 1.30, 5.8, 0.28, "SPARTQA (Mirzaee et al., NAACL 2021) — Nhánh đối chiếu", font_size=11.5, bold=True, color=C_NAVY)
    add_text_box(
        s7, 6.89, 1.58, 5.8, 0.80,
        "• Suy luận không gian định tính trên văn bản NLVR (~53k câu Auto + Human).\n"
        "• 4 dạng câu hỏi (YN, FR, FB, CO); chứng minh LM cần bổ trợ tri thức không gian.",
        font_size=10.8, color=C_TEXT, line_spacing=1.22,
    )

    # Embed real GS-QA empirical chart
    add_picture_fit(s7, FIG_DIR / "fig2_gsqa_baselines_chart.png", 0.45, 2.54, 12.43, 4.46)

    # =========================================================================
    # SLIDE 8: SO SÁNH & KHOẢNG TRỐNG NGHIÊN CỨU (3/3)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_header_footer(
        s8, 8, "03 • CÁC HƯỚNG TIẾP CẬN LIÊN QUAN",
        "So sánh Các Hướng Tiếp cận & Khoảng trống Nghiên cứu cho LM08",
        "Thành viên B",
        "Tóm tắt bằng bảng so sánh cô đọng và chốt lại 3 khoảng trống nghiên cứu cụ thể mà đồ án LM08 sẽ giải quyết: lỗi ảo giác SQL ở LLM nhỏ, suy luận đa nguồn yếu (T7) và thiếu benchmark Spatial KGQA tiếng Việt.",
    )

    add_styled_table(
        s8, 0.55, 1.35, 12.23, 3.85,
        headers=["Hướng tiếp cận", "Biểu diễn không gian", "Cơ chế suy luận", "Ưu điểm chính", "Hạn chế tồn tại"],
        rows=[
            ["Textual Spatial\n(SPARTQA, 2021)", "Văn bản mô tả cảnh +\nluật định tính (RCC-8)", "Fine-tune LM (BERT /\nALBERT) trên ngữ liệu", "Suy luận logic đa bước tốt,\ndữ liệu tổng hợp lớn", "Thiếu tọa độ thực tế, xa rời\nbài toán bản đồ & KG địa lý"],
            ["GeoSPARQL KGQA\n(GeoQA2 / YAGO2geo)", "RDF Triple Store +\nhình học GeoSPARQL", "Semantic Parsing\n(NL → GeoSPARQL)", "Truy vấn chính xác, chuẩn\nhóa ngữ nghĩa chặt chẽ", "Hạ tầng nặng, template cứng,\nít dữ liệu Việt Nam"],
            ["LLM Geospatial QA\n(GS-QA, 2026)", "PostGIS Spatial DB\n(OSM) + Wikipedia", "Direct LLM / RAG /\nText-to-SQL", "Linh hoạt ngôn ngữ tự nhiên,\nhỗ trợ câu hỏi đa nguồn", "Direct/RAG sai số >80%;\nText2SQL lỗi ~50% trên 14B"],
            ["Đề xuất LM08\n(Neuro-Symbolic SKG)", "Spatial KG nhẹ (OSM +\nWikidata + Wiki VI/EN)", "LLM JSON Planner +\nPython Spatial Engine", "Chính xác hình học 100%,\ngọn nhẹ, hỗ trợ tiếng Việt", "Phụ thuộc bước phân rã\nJSON & độ phủ dữ liệu gốc"],
        ],
        col_widths=[2.05, 2.35, 2.35, 2.68, 2.80], font_size=11.0, highlight_last_row=True,
    )

    # Research Gap callout
    add_rect(s8, 0.55, 5.42, 12.23, 1.48, C_AMBER_BG, line_color=C_AMBER, line_pt=1.4, rounded=True)
    add_text_box(s8, 0.75, 5.50, 11.8, 0.32, "KHOẢNG TRỐNG NGHIÊN CỨU (RESEARCH GAP) NHÓM LM08 NHẮM TỚI", font_size=12, bold=True, color=C_AMBER)
    add_bullets(
        s8, 0.75, 5.84, 11.8, 1.0,
        [
            ("Khoảng trống 1 (Kỹ thuật): ", "Làm sao đạt độ chính xác hình học cao trên các LLM nhỏ/miễn phí mà không bị lỗi ảo giác tên cột & hàm PostGIS như Text-to-SQL?"),
            ("Khoảng trống 2 (Đa nguồn & Hướng): ", "Cải thiện mạnh các nhóm câu hỏi khó nhất như T7 (OSM + Wikipedia, F1 hiện chỉ 0.03–0.15) và T10 (lọc hướng towards)."),
            ("Khoảng trống 3 (Dữ liệu Việt Nam): ", "Chưa có bộ benchmark Spatial KGQA đa hình học (Point/Line/Polygon) kiểm chuẩn cho tiếng Việt & địa danh Việt Nam."),
        ],
        font_size=11.3, space_after=3,
    )

    # =========================================================================
    # SLIDE 9: DỮ LIỆU CHUẨN THAM CHIẾU — GS-QA (1/3)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_header_footer(
        s9, 9, "04 • DỮ LIỆU",
        "Bộ Dữ liệu Chuẩn Tham chiếu: GS-QA (arXiv 2026)",
        "Thành viên A",
        "Trình bày đầy đủ thông tin bộ dữ liệu GS-QA đã kiểm chứng trực tiếp từ repo MajidSas/GS-QA: nguồn, quy mô 2.800 câu/28 templates, cấu trúc JSON, và kế hoạch trích xuất tập con phân tầng (224–280 câu) để đánh giá chuẩn trên tài nguyên miễn phí.",
    )

    add_card(
        s9, 0.55, 1.32, 4.75, 5.42,
        "Đặc điểm & Chiến lược chia tập GS-QA",
        [
            ("Nguồn dữ liệu: ", "OpenStreetMap (Mỹ: 5 bảng pois, regions, roads, parks, lakes) + Wikipedia/Wikidata (MajidSas/GS-QA)."),
            ("Quy mô & Split gốc: ", "2.800 cặp QA / 28 templates (100 câu/template). Gốc KHÔNG chia train/dev/test (benchmark zero/few-shot)."),
            ("Cấu trúc question.json: ", "question, sql chuẩn, answer_type, answers (WKT & thuộc tính), question_entities (tọa độ neo)."),
            ("Hạn chế thực tế: ", "Chỉ có tiếng Anh tại Mỹ; đòi hỏi PostgreSQL + PostGIS cục bộ nặng cho toàn nước Mỹ."),
            ("Tập con & Chia dev/test (Seed=42): ", "Trích phân tầng 10 câu/template = 280 câu → Dev 20% (56 câu, chỉ tune prompt) / Test 80% (224 câu, đánh giá kín)."),
        ],
        accent=C_NAVY, bg_color=C_WHITE, body_size=11.2, space_after=6,
    )

    add_text_box(s9, 5.55, 1.32, 7.2, 0.34, "Phân loại 28 Templates trong GS-QA (Ví dụ Input → Đáp án thật)", font_size=13.2, bold=True, color=C_NAVY)
    add_styled_table(
        s9, 5.55, 1.70, 7.23, 5.04,
        headers=["Nhóm đầu ra", "Templates", "Vị từ nổi bật", "Ví dụ Câu hỏi → Đáp án chuẩn (GT)"],
        rows=[
            ["Entity Name\n(12 templates)", "T1 – T12", "range, knn, dir,\ntowards, max", "T10: Closest café moving toward National Electronics Museum from...? → [Tên quán]"],
            ["Multi-Source\n(2 templates)", "T7, T8", "OSM Spatial +\nWikipedia/Wikidata", "T7: When was the nearest museum from Hickory Grove Riverfront established? → 1976"],
            ["Location\n(8 templates)", "T13 – T20", "range / knn +\ndir / towards", "T19: Nearest hotel northeast of Cox Science Center? → POINT(lon lat) / địa chỉ"],
            ["Direction\n(2 templates)", "T21 – T22", "range+angle,\nknn+angle", "T22: Direction to reach nearest university from Hershey? → Hướng (0°–360°)"],
            ["Count & Dist\n(4 templates)", "T23 – T26", "count, knn/range\n+distance", "T26: How far is the nearest golf course from Golden Gate Lookout? → 27.12 km"],
            ["Area & Length\n(2 templates)", "T27 – T28", "area_total,\nlength_total", "T27: Overall area covered by parks in Ohio? → Tổng diện tích (m² / km²)"],
        ],
        col_widths=[1.35, 0.98, 1.55, 3.35], font_size=10.1, header_bg=C_TEAL,
    )
    add_text_box(
        s9, 0.55, 6.78, 12.23, 0.24,
        "Nguồn: Saeedan et al., GS-QA (arXiv:2605.22811v1, 2026) — github.com/MajidSas/GS-QA (benchmark/T1..T28/question.json).",
        font_size=9.2, italic=True, color=C_MUTED,
    )

    # =========================================================================
    # SLIDE 10: DỮ LIỆU VIỆT NAM (ĐIỂM CỘNG) — VN-SpatialKGQA v1.1 (2/3)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_header_footer(
        s10, 10, "04 • DỮ LIỆU",
        "Đóng góp Điểm cộng: Tập VN-SpatialKGQA v1.1 (TP. Hồ Chí Minh)",
        "Thành viên A",
        "Trình bày tập dữ liệu VN-SpatialKGQA v1.1 nhóm đã xây dựng thật cho TP. Hồ Chí Minh (triển khai trước TP.HCM, kiến trúc mô-đun theo REGION_CONFIGS để mở rộng sang Hà Nội và các tỉnh thành khác sau). Nhấn mạnh đầy đủ 3 kiểu hình học và 16 nhóm vị từ.",
    )

    # Top 4 metric mini-pills
    pills = [
        ("127 thực thể", "95 POI • 13 Quận • 19 Đường/Sông", C_NAVY),
        ("1.454 cạnh KG", "within=95 • intersects=39 • near=1.320", C_TEAL),
        ("232 câu QA Việt", "16 nhóm vị từ • Dev=57 / Test=175", C_BLUE),
        ("Mở rộng đa vùng", "Chốt TP.HCM trước → dễ thêm Hà Nội", C_AMBER),
    ]
    for i, (t1, t2, col) in enumerate(pills):
        xx = 0.55 + i * 3.12
        add_rect(s10, xx, 1.26, 2.95, 0.86, C_WHITE, line_color=col, line_pt=1.3, rounded=True)
        add_text_box(s10, xx + 0.10, 1.30, 2.75, 0.36, t1, font_size=14.5, bold=True, color=col)
        add_text_box(s10, xx + 0.10, 1.66, 2.75, 0.38, t2, font_size=9.8, color=C_SLATE)

    # Embed real breakdown chart
    add_picture_fit(s10, FIG_DIR / "fig3_vn_dataset_breakdown.png", 0.45, 2.18, 12.43, 4.10)

    # Compact real Spatial KG JSON snippet bar at bottom
    add_rect(s10, 0.55, 6.32, 12.23, 0.68, C_NAVY_DARK, line_color=C_TEAL, line_pt=1.0, rounded=True)
    add_text_box(
        s10, 0.70, 6.36, 11.95, 0.60,
        'Mẫu Node JSON thật: {"id":"poi:dinh_doc_lap", "aliases":["Dinh Độc Lập","Hội trường Thống Nhất"], "wkt":"POINT(106.6954 10.7770)", "inception_year":1955}\n'
        'Mẫu Edge KG thật:   (poi:dinh_doc_lap) -[within]-> (region:quan_1)   |   (poi:dinh_doc_lap) -[near: 0.57 km, 150.1° Đông Nam]-> (poi:cho_ben_thanh)',
        font_size=9.5, color=C_WHITE, line_spacing=1.28,
    )

    # =========================================================================
    # SLIDE 11: THÁCH THỨC CHẤT LƯỢNG DỮ LIỆU & TIỀN XỬ LÝ (3/3)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_header_footer(
        s11, 11, "04 • DỮ LIỆU",
        "Thách thức Chất lượng Dữ liệu & Quy trình Làm sạch Thực tế (TP.HCM)",
        "Thành viên A",
        "Đây là slide ghi điểm sâu về tư duy dữ liệu: trình bày 4 lỗi thực tế nhóm đã tự phát hiện và xử lý minh bạch trong code (cleaning_rules) thay vì nói lý thuyết chung chung — đặc biệt lỗi tọa độ RMIT lệch Quận 8 và đường trùng tên ngoại thành.",
    )

    issues = [
        (0.55, 1.38, C_CORAL, "1. Thực thể nhiễu & thiếu đồng bộ ranh giới", [
            ("Vấn đề phát hiện: ", "Wikidata quanh TP.HCM lẫn 11 mục nhiễu/đóng cửa (Roller Coaster, Saigon Water Park, Hanoi Int'l American Hospital, thẩm mỹ viện) và 7 POI ngoài 13 quận."),
            ("Cách xử lý: ", "Áp dụng bộ lọc cleaning_rules minh bạch & đồng bộ không gian (require_within_regions=True) → đạt 95/95 POI khớp 100% với 13 Polygon quận."),
        ]),
        (6.83, 1.38, C_AMBER, "2. Sai tọa độ Wikidata & trùng tên đường ngoại thành", [
            ("Vấn đề phát hiện: ", "Tọa độ Đại học RMIT Việt Nam trên Wikidata bị làm tròn lệch sang Quận 8 (10.750, 106.667); truy vấn đường Lê Lợi / CMT8 dính đường trùng tên tận ngoại thành."),
            ("Cách xử lý: ", "Hiệu chỉnh tọa độ RMIT về đúng Quận 7 (10.7294, 106.6939); áp dụng viewbox + bounded=1 trên OSM Nominatim → lấy chuẩn 19/19 tuyến trung tâm Quận 1."),
        ]),
        (0.55, 4.22, C_BLUE, "3. Biến thể tên tiếng Việt & thiếu thuộc tính có cấu trúc", [
            ("Vấn đề phát hiện: ", "Nhiều thực thể trên Wikidata mang tên tiếng Anh (FV Hospital, Bitexco Financial Tower) hoặc thiếu P571 (Chợ Bến Thành null dù Wikipedia ghi năm 1912)."),
            ("Cách xử lý: ", "Chuẩn hóa 7 tên tiếng Việt nhưng giữ nguyên tên tiếng Anh + không dấu trong aliases để đánh giá Entity Grounding; lưu kèm 55 tóm tắt Wikipedia tiếng Việt."),
        ]),
        (6.83, 4.22, C_TEAL, "4. Đảm bảo tính chính xác đáp án (Ground Truth)", [
            ("Quy trình 2 lớp: ", "Lớp 1 — Toàn bộ khoảng cách (Haversine), góc phương vị, tô-pô (within/intersects), diện tích (km²) tính tất định bằng engine spatial_geom.py."),
            ("Kiểm duyệt chéo: ", "Lớp 2 — 2 thành viên rà soát thủ công câu hỏi & mẫu lỗi trên tập dev/test (chia phân tầng 25%/75%) trước khi chốt bản đánh giá cuối kỳ."),
        ]),
    ]
    for xx, yy, col, ttl, its in issues:
        add_card(s11, xx, yy, 5.95, 2.62, ttl, its, accent=col, bg_color=C_WHITE, body_size=11.8, space_after=6)

    # =========================================================================
    # SLIDE 12: CÁC BASELINE SO SÁNH (1/3)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    add_header_footer(
        s12, 12, "05 • MÔ HÌNH & PHƯƠNG PHÁP DỰ KIẾN",
        "Hệ thống 3 Baseline Tham chiếu (Kế thừa Thiết lập GS-QA)",
        "Thành viên B",
        "Trình bày rõ 3 baseline chuẩn sẽ được nhóm cài đặt để so sánh công bằng với phương pháp đề xuất, chạy trên 2 backbone LLM miễn phí và có cơ chế lưu cache JSONL từng câu.",
    )

    baselines = [
        (0.55, C_SLATE, "Baseline 1: Direct LLM Prompting", [
            ("Cơ chế: ", "Gửi trực tiếp câu hỏi (Zero-shot & Few-shot) tới LLM không kèm dữ liệu ngoài."),
            ("Mục đích đánh giá: ", "Đo kiến thức địa lý nội tại của LLM (đặc biệt tại TP.HCM) và định lượng mức độ ảo giác không gian."),
            ("Kỳ vọng từ GS-QA: ", "Làm tạm ổn câu địa danh nổi tiếng, nhưng sai rất nặng ở khoảng cách, đếm và diện tích."),
        ]),
        (4.71, C_BLUE, "Baseline 2: Text-based KG-RAG", [
            ("Cơ chế: ", "Chuyển mô tả thực thể Spatial KG + tóm tắt Wikipedia thành văn bản; truy xuất top-k thực thể liên quan đưa vào prompt LLM."),
            ("Mục đích đánh giá: ", "Đo năng lực kết hợp ngữ cảnh văn bản (giúp câu multi-source), đồng thời phơi bày hạn chế của RAG văn bản với phép toán hình học."),
            ("Kỳ vọng từ GS-QA: ", "Cải thiện nhận diện thực thể nhưng vẫn kém ở tính góc, lọc towards và tổng hợp."),
        ]),
        (8.87, C_AMBER, "Baseline 3: LLM Text-to-Query", [
            ("Cơ chế: ", "Cung cấp schema Spatial KG / bảng SQL (SQLite/DuckDB) để LLM sinh trực tiếp câu truy vấn thực thi lấy kết quả."),
            ("Mục đích đánh giá: ", "Baseline mạnh nhất trong GS-QA; làm mốc đối chứng trực tiếp cho tỷ lệ lỗi cú pháp và ảo giác hàm/cột."),
            ("Kỳ vọng từ GS-QA: ", "Vượt trội Direct/RAG nhưng dễ lỗi tên cột/hàm trên LLM nhỏ & sai tên tiếng Việt."),
        ]),
    ]
    for xx, col, ttl, its in baselines:
        add_card(s12, xx, 1.40, 3.92, 4.25, ttl, its, accent=col, bg_color=C_WHITE, body_size=11.8, space_after=7)

    # Free-tier infrastructure strip at bottom
    add_rect(s12, 0.55, 5.85, 12.23, 1.05, C_BLUE_BG, line_color=C_BLUE, line_pt=1.2, rounded=True)
    add_text_box(s12, 0.75, 5.92, 11.85, 0.30, "THIẾT LẬP CHẠY THỰC NGHIỆM TRÊN 100% TÀI NGUYÊN MIỄN PHÍ", font_size=11.5, bold=True, color=C_BLUE)
    add_text_box(
        s12, 0.75, 6.24, 11.85, 0.58,
        "• 2 Backbone LLM miễn phí đối chứng:  (1) Gemini Flash (Google AI Studio Free Tier)  &  (2) Llama-3.3-70B / Qwen-2.5 (Groq API Free Tier).\n"
        "• Quản trị quota: Lưu cache log dự đoán dạng JSONL ngay sau từng câu (resume tự động nếu chạm rate-limit, không gọi lặp API khi chấm điểm).",
        font_size=11.3, color=C_TEXT, line_spacing=1.28,
    )

    # =========================================================================
    # SLIDE 13: PHƯƠNG PHÁP ĐỀ XUẤT DỰ KIẾN (2/3)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    add_header_footer(
        s13, 13, "05 • MÔ HÌNH & PHƯƠNG PHÁP DỰ KIẾN",
        "Phương pháp Đề xuất Dự kiến: Neuro-Symbolic Spatial KGQA",
        "Thành viên B",
        "Trình bày luồng 4 bước của kiến trúc Neuro-Symbolic Spatial KGQA (ưu tiên #1, có thể tinh chỉnh sau góp ý Seminar). Nhấn mạnh ý tưởng cốt lõi: LLM chỉ làm việc giỏi nhất là hiểu ngôn ngữ & sinh kế hoạch JSON ngắn gọn; toàn bộ toán học hình học giao cho Python tất định.",
    )

    add_text_box(
        s13, 0.55, 1.22, 12.23, 0.36,
        "Phương án ưu tiên #1 (có thể tinh chỉnh hoặc mở rộng theo góp ý Seminar) — Tách biệt suy luận ngôn ngữ (Neural) & tính toán hình học (Symbolic):",
        font_size=12.0, italic=True, color=C_SLATE,
    )

    add_picture_fit(s13, FIG_DIR / "fig4_proposed_architecture.png", 0.45, 1.56, 12.43, 4.22)

    # Bottom 2-column concrete JSON plan + T7/T8 bidirectional multi-source strip
    add_rect(s13, 0.55, 5.84, 6.12, 1.15, C_NAVY_DARK, line_color=C_AMBER, line_pt=1.1, rounded=True)
    add_text_box(s13, 0.70, 5.88, 5.85, 0.26, "Ví dụ JSON kế hoạch từ Bước 1 (Câu đa nguồn T7):", font_size=10.2, bold=True, color=C_AMBER)
    add_text_box(
        s13, 0.70, 6.14, 5.85, 0.80,
        '{"spatial_op": "knn", "anchor": "Nhà thờ Đức Bà Sài Gòn",\n'
        ' "target_category": "museum", "semantic_attr": "inception_year"}\n'
        '→ 3a tìm BT Chứng tích CT (0.75 km) → 3b tra Wikidata → 1975',
        font_size=9.6, color=C_WHITE, line_spacing=1.22,
    )

    add_rect(s13, 6.82, 5.84, 5.96, 1.15, C_PURPLE_BG, line_color=C_PURPLE, line_pt=1.1, rounded=True)
    add_text_box(s13, 6.96, 5.88, 5.68, 0.26, "Xử lý Đa nguồn 2 chiều (T7 & T8 trong GS-QA):", font_size=10.2, bold=True, color=C_PURPLE)
    add_text_box(
        s13, 6.96, 6.14, 5.68, 0.80,
        "• Chiều T7 (OSM → Wiki): 3a tìm thực thể không gian trước → 3b tra thuộc tính Wiki.\n"
        "• Chiều T8 (Wiki → OSM): 3b giải mã thực thể neo từ mô tả Wiki trước (anchor_semantic_query) → 3a thực thi kNN/range trên Spatial KG.",
        font_size=9.8, color=C_TEXT, line_spacing=1.22,
    )

    # =========================================================================
    # SLIDE 14: ĐIỂM KHÁC BIỆT & 3 PHƯƠNG ÁN CÂN NHẮC (3/3)
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    add_header_footer(
        s14, 14, "05 • MÔ HÌNH & PHƯƠNG PHÁP DỰ KIẾN",
        "Điểm Khác biệt so với Tham khảo & Các Phương án Thiết kế Cân nhắc",
        "Thành viên B",
        "Cho thấy nhóm đã phân tích kỹ các phương án thiết kế trong Hướng 1 (A: Neuro-Symbolic Planner, B: Agentic Tool-Calling, C: Hybrid Self-Correcting SQL) và giải thích rõ vì sao chọn A làm ưu tiên #1 trên hạ tầng free tier.",
    )

    add_styled_table(
        s14, 0.55, 1.36, 12.23, 3.65,
        headers=["Phương án", "Cơ chế cốt lõi", "Điểm khác biệt vs. GS-QA", "Ưu / Nhược trên Free Tier", "Trạng thái"],
        rows=[
            ["A. Neuro-Symbolic\nSpatial KGQA", "LLM sinh kế hoạch JSON → Entity Grounding → Python Spatial Engine + Wiki", "Bỏ raw PostGIS SQL → không còn lỗi ảo giác cột/hàm; chuyên biệt tiếng Việt", "1–2 API call/câu, chính xác hình học 100%, dễ làm Ablation Study", "Ưu tiên #1\n(Dự kiến chính)"],
            ["B. Agentic Tool-Calling\n(ReAct / Tools)", "LLM tự gọi lặp lại bộ công cụ không gian (distance, within, wiki...)", "Chuyển từ 1 lượt sinh SQL sang vòng lặp suy luận đa bước", "Linh hoạt câu multi-hop, nhưng tốn 3–6 API call/câu (dễ chạm limit)", "Dự phòng #1 /\nHướng mở rộng"],
            ["C. Hybrid Entity-Linked\nText-to-SQL + Repair", "Entity Linking trước khi sinh SQL + tự sửa lỗi khi truy vấn fail/rỗng", "Bổ sung cơ chế tự phục hồi trên baseline Text-to-SQL của GS-QA", "So sánh trực diện 1–1 GS-QA, nhưng vẫn nhạy cảm cú pháp SQL", "Dự phòng #2"],
        ],
        col_widths=[2.15, 2.75, 2.75, 2.88, 1.70], font_size=10.8, header_bg=C_NAVY,
    )

    # Bottom 3 concrete advantages
    advs = [
        ("1. Đánh trúng lỗi #1 của GS-QA", "Thay cú pháp PostGIS phức tạp bằng JSON schema hữu hạn (~8 toán tử chuẩn) → triệt tiêu 49.7% lỗi cú pháp trên LLM nhỏ.", C_TEAL),
        ("2. Giải quyết câu hỏi Đa nguồn (T7)", "Tách rạch ròi bước tìm thực thể không gian (OSM) rồi truy xuất Wikidata/Wikipedia cho thực thể tìm được → nâng mạnh F1 đa nguồn.", C_PURPLE),
        ("3. Hỗ trợ Tiếng Việt thực tế", "Module Entity Grounding chuẩn hóa có dấu/không dấu & bí danh (BV, ĐH, TP.HCM, FV Hospital) trước khi tính toán.", C_BLUE),
    ]
    for i, (ttl, desc, col) in enumerate(advs):
        xx = 0.55 + i * 4.16
        add_rect(s14, xx, 5.22, 3.92, 1.68, C_WHITE, line_color=col, line_pt=1.3, rounded=True)
        add_text_box(s14, xx + 0.14, 5.30, 3.64, 0.34, ttl, font_size=12.0, bold=True, color=col)
        add_text_box(s14, xx + 0.14, 5.66, 3.64, 1.15, desc, font_size=11.0, color=C_TEXT, line_spacing=1.25)

    # =========================================================================
    # SLIDE 15: KẾ HOẠCH THỰC NGHIỆM & ĐÁNH GIÁ
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    add_header_footer(
        s15, 15, "06 • KẾ HOẠCH THỰC NGHIỆM & ĐÁNH GIÁ",
        "Ma trận Thực nghiệm & Bộ Độ đo Đánh giá Tự động",
        "Thành viên B",
        "Trả lời rõ 4 câu hỏi yêu cầu của Seminar Mục 6: dùng độ đo nào, phản ánh khía cạnh gì, tại sao chọn, và so sánh những mô hình nào. Bổ sung tiêu chí LLM-as-a-judge / kiểm chứng thủ công.",
    )

    add_styled_table(
        s15, 0.55, 1.35, 12.23, 3.65,
        headers=["Kiểu đầu ra", "Độ đo tự động đề xuất", "Khía cạnh phản ánh & Lý do lựa chọn"],
        rows=[
            ["Tên / Danh sách thực thể\n(name, multi_source)", "Exact Match (EM),\nToken F1 & Set F1", "Đo độ chính xác tuyệt đối và mức độ đầy đủ khi câu trả lời gồm nhiều địa danh (range+name); tương thích trực tiếp GS-QA."],
            ["Số học không gian\n(distance, area, length, count)", "Relative Error (MAPE ↓, cap=1.0),\nAcc@5% / @10% (↑), Attempted%", "Đo độ lệch thực tế |y−ŷ|/y; kẹp tối đa 1.0 tránh outlier (y=0 chấm EM riêng) và báo cáo song song tỷ lệ Attempted Rate như GS-QA."],
            ["Phương hướng / Góc\n(angle)", "8-Direction Accuracy (↑) &\nNormalized Angular Error (↓)", "Đo đồng thời phân loại 8 hướng chính (Bắc, Đông Bắc...) và độ lệch góc vòng tròn min(|Δθ|, 360°−|Δθ|)/180° ∈ [0,1] theo GS-QA."],
            ["Vị trí / Tọa độ\n(loc)", "Geodesic Distance Error (km ↓)\n& Address F1 (↑)", "Đo sai số khoảng cách thực tế trên mặt cầu WGS84 giữa tọa độ dự đoán và ground truth (kế thừa evaluate.py của GS-QA)."],
        ],
        col_widths=[2.65, 3.15, 6.43], font_size=11.0, header_bg=C_NAVY,
    )

    # Matrix & Judge cards at bottom
    add_card(
        s15, 0.55, 5.18, 6.02, 1.72,
        "Ma trận So sánh Thực nghiệm",
        [
            ("4 Phương pháp: ", "Direct LLM • Text KG-RAG • Text-to-Query • Neuro-Symbolic (Đề xuất)."),
            ("2 Bộ dữ liệu: ", "GS-QA subset (280 câu: 56 dev / 224 test EN) & VN-SpatialKGQA v1.1 (57 dev / 175 test VI)."),
            ("2 Backbone LLM miễn phí: ", "Gemini Flash vs. Llama-3.3-70B / Qwen (Groq)."),
        ],
        accent=C_TEAL, bg_color=C_TEAL_BG, body_size=11.0, space_after=4,
    )

    add_card(
        s15, 6.76, 5.18, 6.02, 1.72,
        "Đánh giá Bổ sung (Human & LLM-as-a-Judge)",
        [
            ("Rubric 3 mức (temp=0): ", "2 = Đúng hoàn toàn & đúng đơn vị; 1 = Đúng thực thể nhưng lệch nhẹ số/hướng; 0 = Sai / ảo giác."),
            ("Chống self-preference bias: ", "Chấm chéo khác họ model (Gemini chấm Llama/Qwen và ngược lại), chỉ làm kênh bổ trợ cho câu mở."),
            ("Đo đồng thuận (Inter-rater): ", "2 thành viên chấm mù 50 mẫu ngẫu nhiên → tính Cohen's Kappa (κ) & % đồng thuận với Judge."),
        ],
        accent=C_PURPLE, bg_color=C_PURPLE_BG, body_size=10.7, space_after=4,
    )

    # =========================================================================
    # SLIDE 16: KẾ HOẠCH PHÂN TÍCH KẾT QUẢ
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    add_header_footer(
        s16, 16, "07 • KẾ HOẠCH PHÂN TÍCH KẾT QUẢ",
        "Kế hoạch Phân tích Định lượng (Ablation) & Định tính (Error Analysis)",
        "Thành viên B",
        "Khẳng định nhóm không chỉ nộp bảng điểm số mà sẽ mổ xẻ nguyên nhân định lượng (phân rã theo 6 vị từ + Ablation Study 3 thành phần) và định tính (phân loại 4 nhóm lỗi trên 50–100 ca sai kèm ví dụ cụ thể).",
    )

    add_card(
        s16, 0.55, 1.40, 5.95, 5.42,
        "A. Phân tích Định lượng (Quantitative & Ablation)",
        [
            ("1. So sánh tổng thể & theo 6 nhóm vị từ: ", "Tách điểm số riêng cho knn, range, direction/towards, within/intersects, đo lường số và multi-source để chứng minh cải thiện rõ nhất ở nhóm khó."),
            ("2. So sánh xuyên ngôn ngữ (EN vs. VI): ", "Đánh giá độ chênh lệch hiệu năng giữa GS-QA (tiếng Anh) và VN-SpatialKGQA (tiếng Việt TP.HCM)."),
            ("3. Ablation Study (Bật / Tắt từng thành phần):", ""),
            ("   • Bỏ Deterministic Spatial Engine: ", "Đo mức sụt giảm khi để LLM tự ước lượng khoảng cách/góc."),
            ("   • Bỏ Vietnamese Entity Grounding: ", "Đo tác động với địa danh tiếng Việt có dấu/không dấu/viết tắt."),
            ("   • Bỏ Self-Verifier / Fallback: ", "Đo tỷ lệ truy vấn rỗng hoặc lệch kiểu dữ liệu."),
            ("4. Phân tích chi phí suy luận: ", "Đo số lượt gọi API & độ trễ trung bình mỗi câu hỏi."),
        ],
        accent=C_NAVY, bg_color=C_WHITE, body_size=11.7, space_after=6,
    )

    add_card(
        s16, 6.83, 1.40, 5.95, 5.42,
        "B. Phân tích Định tính (Qualitative & Error Analysis)",
        [
            ("1. Phân loại lỗi trên 50–100 ca thất bại (Error Taxonomy):", ""),
            ("   • Lỗi phân rã (Planning Error): ", "LLM chọn sai toán tử không gian (nhầm range vs. knn hoặc sai hướng)."),
            ("   • Lỗi liên kết thực thể (Grounding Error): ", "Không khớp được tên tắt, tên cũ hoặc tên trùng nhau."),
            ("   • Lỗi đa nguồn (Multi-source Error): ", "Tìm đúng thực thể OSM nhưng trích sai thông tin từ Wikipedia/Wikidata."),
            ("   • Lỗi độ phủ dữ liệu (KG Incompleteness): ", "Thực thể có thật ngoài đời nhưng thiếu trong Spatial KG."),
            ("2. Case Studies song song (Đúng vs. Sai): ", "Trình bày ví dụ cụ thể nơi Neuro-Symbolic sửa được lỗi ảo giác của Direct/RAG/Text2SQL, và các ca khó vẫn còn thất bại để rút ra hướng cải tiến."),
        ],
        accent=C_TEAL, bg_color=C_TEAL_BG, body_size=11.7, space_after=6,
    )

    # =========================================================================
    # SLIDE 17: HƯỚNG PHÁT TRIỂN & LỘ TRÌNH GIAI ĐOẠN 2
    # =========================================================================
    s17 = prs.slides.add_slide(blank)
    add_header_footer(
        s17, 17, "08 • HƯỚNG PHÁT TRIỂN",
        "Hướng Phát triển Dự kiến & Lộ trình Hoàn thiện Giai đoạn 2",
        "Thành viên A",
        "Nêu 4 hướng mở rộng xuất phát trực tiếp từ những vấn đề quan sát được trong khảo sát và quá trình xây dựng dữ liệu TP.HCM, kèm lộ trình 4 bước gọn gàng từ sau Seminar đến nộp ACL Short Paper 4 trang.",
    )

    future_cards = [
        (0.55, 1.38, C_TEAL, "1. Mở rộng Dữ liệu Đa tỉnh Việt Nam", [
            ("Tái sử dụng pipeline REGION_CONFIGS để mở rộng từ TP.HCM sang Hà Nội, Đà Nẵng và cấp 63 tỉnh/thành."),
            ("Bổ sung thuộc tính ngữ nghĩa giàu hơn từ Wikipedia tiếng Việt cho câu hỏi multi-hop."),
        ]),
        (6.83, 1.38, C_BLUE, "2. Nâng cấp Mô hình (Agentic Reflection)", [
            ("Kết hợp cơ chế tự phản hồi (self-reflection) cho phép LLM tự sửa kế hoạch JSON khi truy vấn trả về rỗng."),
            ("Thử nghiệm mô hình open-source nhỏ (Qwen2.5-7B) chạy cục bộ trên Colab/Kaggle Free."),
        ]),
        (0.55, 3.65, C_AMBER, "3. Kiểm thử Độ bền (Robustness)", [
            ("Lấy cảm hứng từ tập GeoQuestions_w: kiểm thử câu hỏi tiếng Việt không dấu, sai chính tả hoặc dùng tên gọi dân gian."),
            ("Đánh giá khả năng phát hiện câu hỏi không thể trả lời (unanswerable / ngoài KG)."),
        ]),
        (6.83, 3.65, C_PURPLE, "4. Ứng dụng Trực quan hóa Bản đồ", [
            ("Xây dựng giao diện demo Interactive Map QA hiển thị câu trả lời kèm vị trí, bán kính và tia hướng ngay trên bản đồ TP.HCM."),
            ("Tăng khả năng giải thích (explainability) cho người dùng cuối."),
        ]),
    ]
    for xx, yy, col, ttl, its in future_cards:
        add_card(s17, xx, yy, 5.95, 2.08, ttl, its, accent=col, bg_color=C_WHITE, body_size=11.4, space_after=5)

    # Bottom Phase-2 roadmap bar
    add_rect(s17, 0.55, 5.92, 12.23, 0.98, C_NAVY, rounded=True)
    add_text_box(s17, 0.75, 5.98, 11.85, 0.28, "LỘ TRÌNH GIAI ĐOẠN 2 (SAU SEMINAR → NỘP BÁO CÁO CUỐI KỲ)", font_size=10.8, bold=True, color=C_AMBER)
    add_text_box(
        s17, 0.75, 6.28, 11.85, 0.52,
        "2A. Hoàn thiện & kiểm duyệt chéo data  →  2B. Chạy 3 Baselines + Proposed + Ablation (cache JSONL)  →  "
        "2C. Phân tích định lượng & Error Analysis  →  2D. Viết ACL Short Paper (≤4 trang EN) + Nộp code/data Google Drive",
        font_size=11.0, bold=True, color=C_WHITE, line_spacing=1.22,
    )

    # =========================================================================
    # SLIDE 18: TÀI LIỆU THAM KHẢO HỌC THUẬT (1/2)
    # =========================================================================
    s18 = prs.slides.add_slide(blank)
    add_header_footer(
        s18, 18, "09 • TÀI LIỆU THAM KHẢO",
        "Tài liệu Tham khảo Học thuật (Academic References)",
        "Thành viên A",
        "Liệt kê đầy đủ, chuẩn trích dẫn học thuật các công trình chính được khảo sát và đối chiếu trong Seminar.",
    )

    refs = [
        ("[1] GS-QA (Tài liệu tham khảo chính #1): ",
         "Saeedan, M., Rashid, M. S., Eldawy, A., & Hristidis, V. (2026). GS-QA: A Benchmark for Geospatial Question Answering. arXiv preprint arXiv:2605.22811v1. https://arxiv.org/pdf/2605.22811v1"),
        ("[2] SPARTQA (Tài liệu tham khảo chính #2): ",
         "Mirzaee, R., Rajaby Faghihi, H., Ning, Q., & Kordjamshidi, P. (2021). SPARTQA: A Textual Question Answering Benchmark for Spatial Reasoning. Proceedings of NAACL-HLT 2021, pp. 4582–4598. https://aclanthology.org/2021.naacl-main.364/"),
        ("[3] GeoQA2 & GeoQuestions1089: ",
         "Kefalidis, S.-A., Punjani, D., Tsalapati, E., Plas, K., Pollali, M.-A., Mostafavi, M., & Koubarakis, M. (2023). Benchmarking Geospatial Question Answering Engines Using the Dataset GeoQuestions1089. International Semantic Web Conference (ISWC)."),
        ("[4] YAGO2geo: ",
         "Karalis, N., Mandilaras, G., & Koubarakis, M. (2019). Extending the YAGO2 Knowledge Graph with Precise Geospatial Knowledge. International Semantic Web Conference (ISWC 2019)."),
        ("[5] WorldKG: ",
         "Dsouza, A., Tempelmeier, N., Yu, R., Gottschalk, S., & Demidova, E. (2021). WorldKG: A World-Scale Geographic Knowledge Graph. Proceedings of CIKM 2021."),
    ]
    add_rect(s18, 0.55, 1.40, 12.23, 5.45, C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True)
    add_bullets(s18, 0.80, 1.60, 11.75, 5.10, refs, font_size=12.8, bullet_char="", space_after=14, line_spacing=1.32)

    # =========================================================================
    # SLIDE 19: NGUỒN DỮ LIỆU, MÃ NGUỒN & CẢM ƠN (2/2)
    # =========================================================================
    s19 = prs.slides.add_slide(blank)
    add_header_footer(
        s19, 19, "09 • TÀI LIỆU THAM KHẢO & NGUỒN",
        "Nguồn Dữ liệu, Mã nguồn mở & Ghi nhận Trích dẫn",
        "Thành viên A & B",
        "Ghi rõ nguồn mã nguồn, dữ liệu mở và hình ảnh/số liệu đã dùng trong Seminar, sau đó mời thầy/cô và các bạn đặt câu hỏi góp ý cho phạm vi và phương pháp dự kiến của nhóm.",
    )

    add_card(
        s19, 0.55, 1.40, 12.23, 3.65,
        "Mã nguồn, Bộ dữ liệu Mở & Nguồn Hình ảnh / Số liệu trong Seminar",
        [
            ("Mã nguồn & Số liệu GS-QA (Slide 2, 7, 9): ", "https://github.com/MajidSas/GS-QA — trích từ parsed_eval_by_output_type.csv, name_parsed_scores.csv, sql_error_summary.csv và evaluate.py."),
            ("Dữ liệu Bản đồ & Hình học TP.HCM (Slide 5, 10, 11): ", "OpenStreetMap Contributors (ODbL) qua Nominatim API & Overpass API (https://www.openstreetmap.org)."),
            ("Tri thức Ngữ nghĩa & Đa nguồn: ", "Wikidata SPARQL Service (CC0, https://query.wikidata.org) và Wikipedia tiếng Việt REST API (CC BY-SA 4.0, https://vi.wikipedia.org)."),
            ("Định dạng Báo cáo Cuối kỳ: ", "ACL Style Files — Short Paper Template (https://github.com/acl-org/acl-style-files)."),
            ("Kho mã nguồn & Dữ liệu Đồ án LM08: ", "https://github.com/trinhhanh105/LM08 (gồm Spatial KG TP.HCM v1.1, VN-SpatialKGQA 232 câu và script tái lập)."),
        ],
        accent=C_NAVY, bg_color=C_WHITE, body_size=11.8, space_after=8,
    )

    # Closing Thank You / Q&A banner
    add_rect(s19, 0.55, 5.28, 12.23, 1.55, C_NAVY, rounded=True)
    add_rect(s19, 0.55, 5.28, 0.22, 1.55, C_TEAL)
    add_text_box(
        s19, 0.95, 5.42, 11.5, 0.55,
        "Cảm ơn Thầy/Cô và các bạn đã lắng nghe!",
        font_size=24, bold=True, color=C_WHITE,
    )
    add_text_box(
        s19, 0.95, 6.02, 11.5, 0.65,
        "Nhóm LM08 (Trịnh Hạnh – Nguyễn Thanh Nguyên) rất mong nhận được góp ý cho phạm vi bài toán, dữ liệu TP.HCM và phương pháp dự kiến.\n"
        "Mời Thầy/Cô và các bạn đặt câu hỏi (Q&A).",
        font_size=12.5, color=RGBColor(0xCB, 0xD5, 0xE1), line_spacing=1.3,
    )

    # Save PPTX
    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print(f"[SAVED] {OUT_PPTX} ({len(prs.slides)} slides)")

    # Export printable speaker notes script
    lines = [
        "# Kịch bản Thuyết trình Seminar — Đề tài LM08 (19 Slides)",
        "",
        "> **Thời lượng gợi ý:** 12–15 phút (khoảng 35–50 giây/slide) + 5 phút Q&A.",
        "> **Phân vai gợi ý:** Thành viên A (Slide 1–5, 9–11, 17–19) • Thành viên B (Slide 6–8, 12–16).",
        "",
    ]
    for num, ttl, spk, note in SPEAKER_NOTES_LOG:
        lines.append(f"## Slide {num}: {ttl}")
        lines.append(f"- **Người trình bày gợi ý:** {spk}")
        lines.append(f"- **Ghi chú nói:** {note}")
        lines.append("")
    OUT_NOTES.write_text("\n".join(lines), encoding="utf-8")
    print(f"[SAVED] {OUT_NOTES}")


if __name__ == "__main__":
    build_deck()
