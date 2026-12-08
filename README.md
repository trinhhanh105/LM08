# LM08 — Research on Question Answering Methods over Spatial Knowledge Graphs

Đồ án cuối kỳ môn **Xử lý Ngôn ngữ Tự nhiên (NLP)** — Mã đề tài **LM08**.

- **Thành viên nhóm:**
  - Trịnh Hạnh — MSSV: `21127040`
  - Nguyễn Thanh Nguyên — MSSV: `24127468`
- **Tài liệu yêu cầu từ giảng viên:** [LM-code_requirements.pdf](LM-code_requirements.pdf)
- **Tài liệu tham khảo khởi đầu:**
  - [GS-QA: A Benchmark for Geospatial Question Answering (arXiv:2605.22811v1, 2026)](https://arxiv.org/pdf/2605.22811v1) — Repo gốc: https://github.com/MajidSas/GS-QA
  - [SPARTQA: A Textual Question Answering Benchmark for Spatial Reasoning (NAACL 2021)](https://aclanthology.org/2021.naacl-main.364/)

---

## 1. Hướng dẫn đọc nhanh cho thành viên cùng nhóm

Nếu bạn mới mở repo này lần đầu, hãy đọc các tài liệu trong thư mục `docs/` theo đúng thứ tự **0 → 3** để nắm toàn bộ bức tranh đồ án trong ~15 phút:

| Thứ tự | Tài liệu | Nội dung chính |
| :---: | :--- | :--- |
| **0** | [docs/00_project_plan.md](docs/00_project_plan.md) | **Kế hoạch tổng thể 2 giai đoạn** (Seminar 1–2 tuần & Báo cáo ACL Short Paper 4 trang), so sánh 3 hướng tiếp cận, stack 100% miễn phí, phân vai 2 thành viên & quản trị rủi ro. |
| **1** | [docs/01_literature_and_scope.md](docs/01_literature_and_scope.md) | **Phạm vi bài toán & Tổng hợp tài liệu:** Mô tả bài toán độc lập (Input/Output/Scope/Ví dụ), phân tích GS-QA, SPARTQA, WorldKG/YAGO2geo/GeoQA2, bảng so sánh 3 hướng và 3 phương án phương pháp dự kiến. |
| **2** | [docs/02_seminar_slide_outline.md](docs/02_seminar_slide_outline.md) | **Dàn ý chi tiết 19 slide Seminar** (≤ 20 slide theo đúng quy định), khớp 1–1 với 9 mục yêu cầu, gợi ý sơ đồ từng slide & 5 câu hỏi phản biện dự phòng. |
| **3** | [docs/03_gsqa_dataset_analysis.md](docs/03_gsqa_dataset_analysis.md) | **Phân tích dữ liệu & số liệu thật của GS-QA:** Toàn bộ 28 templates (`T1`–`T28`), công thức độ đo, bảng điểm 9 baseline gốc và bảng phân tích lỗi SQL (`sql_error_summary.csv`). |
| **4** | [docs/04_seminar_qa_defense.md](docs/04_seminar_qa_defense.md) | **Bộ 16 câu hỏi phản biện Seminar & trả lời chi tiết:** Bao phủ 9 mục yêu cầu Mục II, có cả bản trả lời ngắn 30–45s và giải thích kỹ thuật chi tiết (mẫu JSON `T7`/`T8`, độ đo, xử lý lỗi dữ liệu TP.HCM). |

---

## 2. Tóm tắt các quyết định đã chốt & Tiến độ hiện tại

### Các quyết định chính
1. **Hướng bài toán chính (Đã chốt):** **Hướng 1 — Geospatial Knowledge Graph QA (Geospatial KGQA)** trên 100% tài nguyên miễn phí.
   - *Lưu ý:* **Hướng 2 (SPARTQA)** và **Hướng 3 (GeoSPARQL / YAGO2geo)** vẫn được bảo lưu đầy đủ trong tài liệu để so sánh trong *Related Work* và dự phòng chuyển hướng sau Seminar nếu cần.
2. **Phương pháp cụ thể trong Hướng 1 (Chưa khóa cứng — trạng thái *Dự kiến*):** Ưu tiên #1 là **Neuro-Symbolic Spatial KGQA** (LLM phân rã kế hoạch JSON + Entity Grounding tiếng Việt + bộ tính toán hình học Python tất định), giữ dự phòng *Agentic Tool-Calling* và *Hybrid Text-to-SQL + Self-Correction*.
3. **Dữ liệu mở rộng lấy điểm cộng Việt Nam / Tiếng Việt (`VN-SpatialKGQA`):** Triển khai **TP. Hồ Chí Minh trước**, thiết kế mô-đun theo `REGION_CONFIGS` để mở rộng sang Hà Nội và các tỉnh/thành khác sau.

### Những gì đã hoàn thành
- [x] Phân tích toàn bộ yêu cầu từ [LM-code_requirements.pdf](LM-code_requirements.pdf) và lập kế hoạch 2 giai đoạn ([docs/00_project_plan.md](docs/00_project_plan.md)).
- [x] Khảo sát trực tiếp repo chính thức `MajidSas/GS-QA` (2.800 câu hỏi, 28 templates, 9 baselines, bảng lỗi SQL) → [docs/03_gsqa_dataset_analysis.md](docs/03_gsqa_dataset_analysis.md).
- [x] Soạn dàn ý chi tiết **19 slide Seminar** → [docs/02_seminar_slide_outline.md](docs/02_seminar_slide_outline.md).
- [x] Xây dựng engine hình học thuần Python (Point, LineString, Polygon — **không cần cài thư viện ngoài**): [src/data/spatial_geom.py](src/data/spatial_geom.py).
- [x] Thu thập, **làm sạch có kiểm chuẩn** & xây dựng **Spatial KG đa hình học TP. Hồ Chí Minh** từ Wikidata SPARQL + OSM Nominatim (`polygon_geojson=1`) + Wikipedia tiếng Việt:
  - **127 thực thể nội thành sạch:** `95` POI nội thành (`23` bệnh viện, `16` đại học, `8` bảo tàng, `13` công viên, `35` địa danh — đã lọc bỏ 11 thực thể nhiễu/đóng cửa, lọc đồng bộ 7 POI ngoài 13 quận, chuẩn hóa 7 tên tiếng Việt, sửa tọa độ `Đại học RMIT Việt Nam` về đúng Quận 7), `13` Polygon quận nội thành thật (diện tích khớp thực tế), `19` LineString (`5` sông/kênh gồm *Sông Sài Gòn, Kênh Nhiêu Lộc - Thị Nghè, Kênh Tàu Hủ, Kênh Tẻ, Kênh Đôi* + `14` trục đường lớn gồm *Nguyễn Huệ, Lê Lợi, Đồng Khởi, Lê Duẩn, Lý Tự Trọng, Tôn Đức Thắng, Nam Kỳ Khởi Nghĩa, Điện Biên Phủ, Võ Văn Kiệt...*).
  - **1.454 cạnh quan hệ không gian (đồng bộ 100%):** `within = 95`, `intersects = 39`, `near (≤ 1.5 km) = 1.320`.
  - File dữ liệu: [data/vn_spatial_kg/hcmc_spatial_kg.json](data/vn_spatial_kg/hcmc_spatial_kg.json) và [data/vn_spatial_kg/hcmc_kg_stats.json](data/vn_spatial_kg/hcmc_kg_stats.json).
- [x] Sinh tập benchmark **`VN-SpatialKGQA v1.1`** gồm **232 cặp hỏi–đáp tiếng Việt** trên **16 loại vị từ không gian & đa nguồn**, đã chia phân tầng `dev` (57 câu) / `test` (175 câu):
  - Toàn bộ: [data/vn_spatial_kg/vn_hcmc_qa_v1.json](data/vn_spatial_kg/vn_hcmc_qa_v1.json)
  - Dev / Test: [vn_hcmc_qa_v1_dev.json](data/vn_spatial_kg/vn_hcmc_qa_v1_dev.json) | [vn_hcmc_qa_v1_test.json](data/vn_spatial_kg/vn_hcmc_qa_v1_test.json)
- [x] Hoàn thiện **bộ 19 slide Seminar PowerPoint (≤ 20 slide)** kèm 4 hình/biểu đồ 300 DPI từ dữ liệu thật và kịch bản thuyết trình:
  - Slide trình chiếu: [slides/LM08_Seminar_Spatial_KGQA.pptx](slides/LM08_Seminar_Spatial_KGQA.pptx)
  - Kịch bản nói cho 2 thành viên: [slides/speaker_notes.md](slides/speaker_notes.md)
  - 4 hình 300 DPI (`slides/figures/`): bản đồ Spatial KG TP.HCM + zoom Quận 1, biểu đồ GS-QA & lỗi SQL, phân bố `VN-SpatialKGQA v1.1`, sơ đồ kiến trúc Neuro-Symbolic.

### Việc cần 2 thành viên phối hợp tiếp theo
- [ ] Mở [slides/LM08_Seminar_Spatial_KGQA.pptx](slides/LM08_Seminar_Spatial_KGQA.pptx) kiểm tra trực quan, chốt **Vai A / Vai B** và tổng duyệt thuyết trình Seminar (12–15 phút).
- [ ] *(Giai đoạn 2 — sau Seminar)* Trích tập con phân tầng GS-QA vào `data/gsqa/`, kiểm duyệt chéo câu hỏi `VN-SpatialKGQA v1.1`, cài đặt 3 baseline + phương pháp đề xuất trong `src/models/`, đánh giá & phân tích lỗi trong `src/eval/`, viết báo cáo **ACL Short Paper 4 trang tiếng Anh** trong `report/`.

---

## 3. Cấu trúc thư mục

```text
LM08/
├── README.md                              # Trang tổng quan & hướng dẫn đọc repo
├── info.txt                               # Thông tin đề tài & 2 thành viên
├── LM-code_requirements.pdf               # Yêu cầu chính thức từ giảng viên
├── docs/
│   ├── 00_project_plan.md                 # Kế hoạch tổng thể 2 giai đoạn & phân vai
│   ├── 01_literature_and_scope.md         # Mô tả bài toán, phạm vi & tổng hợp tài liệu
│   ├── 02_seminar_slide_outline.md        # Dàn ý chi tiết 19 slide Seminar + Q&A
│   ├── 03_gsqa_dataset_analysis.md        # Phân tích thật 28 templates & 9 baselines GS-QA
│   └── 04_seminar_qa_defense.md           # 16 câu hỏi phản biện Seminar & trả lời chi tiết
├── data/
│   ├── gsqa/                              # (Tùy chọn) Clone repo GS-QA về data/gsqa/repo
│   └── vn_spatial_kg/
│       ├── hcmc_spatial_kg.json           # Spatial KG TP.HCM sạch (127 thực thể, 1.454 cạnh)
│       ├── hcmc_kg_stats.json             # Thống kê & báo cáo làm sạch Spatial KG TP.HCM
│       ├── vn_hcmc_qa_v1.json             # 232 cặp QA tiếng Việt (16 nhóm vị từ)
│       ├── vn_hcmc_qa_v1_dev.json         # Tập dev (57 câu)
│       ├── vn_hcmc_qa_v1_test.json        # Tập test (175 câu)
│       ├── hcmc_mini_kg.json              # Bản prototype mini ban đầu (18 thực thể)
│       └── hcmc_mini_qa.json              # 5 câu QA mẫu đầu tiên
├── src/
│   ├── data/
│   │   ├── spatial_geom.py                # Engine hình học thuần Python (Point/Line/Polygon)
│   │   ├── build_hcmc_spatial_kg.py       # Crawler Wikidata + OSM Nominatim + Wikipedia VI
│   │   ├── generate_vn_qa.py              # Bộ sinh câu hỏi VN-SpatialKGQA v1 (dev/test)
│   │   └── build_hcmc_mini_kg.py          # Script prototype mini ban đầu (Overpass API)
│   ├── models/                            # (Giai đoạn 2) Baselines & Proposed Method
│   └── eval/                              # (Giai đoạn 2) Metrics & Error Analysis
├── notebooks/                             # Notebook khám phá dữ liệu & thực nghiệm
├── slides/
│   ├── LM08_Seminar_Spatial_KGQA.pptx     # Bộ 19 slide Seminar hoàn chỉnh (16:9, có Notes)
│   ├── speaker_notes.md                   # Kịch bản thuyết trình cho 2 thành viên
│   ├── generate_figures.py                # Script sinh 4 hình/biểu đồ 300 DPI từ dữ liệu thật
│   ├── build_seminar_pptx.py              # Script dựng tự động bộ 19 slide PowerPoint
│   └── figures/                           # 4 hình/biểu đồ 300 DPI nhúng trong slide
└── report/                                # Báo cáo cuối kỳ ACL Short Paper (≤ 4 trang)
```

---

## 4. Hướng dẫn chạy lại trên máy cục bộ

Các script dữ liệu hiện tại chỉ dùng **Python 3.10+ chuẩn** (chưa cần cài thêm package ngoài):

```bash
# 1. Tái sinh lại tập VN-SpatialKGQA v1 (dev/test) từ Spatial KG có sẵn (< 1 giây)
python src/data/generate_vn_qa.py

# 2. (Tùy chọn) Thu thập lại Spatial KG TP.HCM từ Wikidata + OSM Nominatim + Wikipedia VI (~2 phút, tự lưu cache)
python src/data/build_hcmc_spatial_kg.py

# 3. (Tùy chọn) Clone benchmark gốc GS-QA để đối chiếu cục bộ (đã đưa vào .gitignore)
git clone --depth 1 https://github.com/MajidSas/GS-QA.git data/gsqa/repo
```
