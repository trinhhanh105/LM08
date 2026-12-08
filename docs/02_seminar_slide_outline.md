# Dàn ý Chi tiết Seminar — Đề tài LM08 (19 Slides ≤ 20 Slides)

> **Quy định từ `LM-code_requirements.pdf`:**
> - Tổng số slide: **không quá 20 slide** (bao gồm slide tiêu đề và tài liệu tham khảo).
> - **Không bắt buộc** có kết quả huấn luyện/thực nghiệm cuối cùng lúc Seminar.
> - Ưu tiên **sơ đồ kiến trúc, bảng so sánh, hình ảnh minh họa**, tránh nhiều chữ/công thức và tránh tốn nhiều slide chỉ để tóm tắt 1 bài báo.
> - Ghi nguồn rõ ràng cho mọi hình ảnh, bảng biểu, số liệu trích từ tài liệu khác.

---

## Tổng quan phân bổ 19 Slide (Đề xuất chia đôi 2 thành viên)

| Phần yêu cầu (PDF Phần II) | Số slide | Slide số | Người trình bày gợi ý |
| :--- | :---: | :---: | :--- |
| Slide tiêu đề | 1 | Slide 1 | Thành viên A |
| 1. Giới thiệu & Động lực | 2 | Slide 2–3 | Thành viên A |
| 2. Mô tả bài toán | 2 | Slide 4–5 | Thành viên A |
| 3. Các hướng tiếp cận liên quan | 3 | Slide 6–8 | Thành viên B |
| 4. Dữ liệu (GS-QA & `VN-SpatialKGQA`) | 3 | Slide 9–11 | Thành viên A |
| 5. Mô hình / Phương pháp dự kiến | 3 | Slide 12–14 | Thành viên B |
| 6. Kế hoạch thực nghiệm & Đánh giá | 1 | Slide 15 | Thành viên B |
| 7. Kế hoạch phân tích kết quả | 1 | Slide 16 | Thành viên B |
| 8. Hướng phát triển | 1 | Slide 17 | Thành viên A |
| 9. Tài liệu tham khảo | 2 | Slide 18–19 | Kết thúc / Q&A |

---

## Chi tiết nội dung từng Slide

### Slide 1 — Tiêu đề (Title Slide)
* **Nội dung:**
  * Mã đề tài: **LM08**
  * Tên đề tài: *Research on Question Answering Methods over Spatial Knowledge Graphs*
  * Thành viên nhóm: Trịnh Hạnh (21127040) – Nguyễn Thanh Nguyên (24127468)
  * Môn học / Học kỳ / Ngày báo cáo.
* **Hình ảnh gợi ý:** Hình nền tinh tế kiểu bản đồ tối giản nối các nút đồ thị (Map + Graph overlay).

---

### Mục 1: Giới thiệu và Động lực (2 slides)

#### Slide 2 — Bối cảnh & Vì sao bài toán đáng quan tâm?
* **Thông điệp chính:** LLM giỏi trả lời kiến thức tổng quát nhưng thường **"ảo giác không gian" (spatial hallucination)** khi gặp câu hỏi cần tọa độ chính xác, khoảng cách, phương hướng hay kết hợp bản đồ + tri thức sự kiện.
* **Trình bày trực quan:** 1 ảnh minh họa nhỏ *“Tình huống thất bại thực tế”*: hỏi trực tiếp LLM một câu về khoảng cách / hướng giữa 2 địa điểm ở Việt Nam → LLM trả lời sai khoảng cách/hướng so với bản đồ thực tế.
* **Ý chính ngắn gọn (3 bullet):**
  * Dữ liệu không gian (OSM) và tri thức ngữ nghĩa (Wikipedia/KG) tồn tại tách rời.
  * Người dùng phổ thông đặt câu hỏi bằng ngôn ngữ tự nhiên, không thể tự viết Spatial SQL / GeoSPARQL.
  * Kết nối LLM với **Spatial Knowledge Graph** là chìa khóa để hỏi đáp địa không gian đáng tin cậy.

#### Slide 3 — Ứng dụng thực tế của Spatial KGQA
* **Trình bày trực quan:** 4 ô icon (2x2 grid) minh họa 4 ứng dụng đời thực:
  1. **Trợ lý bản đồ & Du lịch thông minh:** Tìm địa điểm theo phương hướng + ràng buộc ngữ nghĩa (*"Di tích lịch sử gần sông Sài Gòn ở phía Đông..."*).
  2. **Đô thị thông minh & Quy hoạch:** Thống kê mật độ bệnh viện/trường học trong bán kính hoặc ranh giới quận/huyện.
  3. **Ứng phó thiên tai & Logistics:** Xác định khu vực giao nhau với vùng ngập/đường sông, cơ sở y tế gần nhất.
  4. **Hỏi đáp tri thức địa lý tiếng Việt:** Hỗ trợ giáo dục và tra cứu hành chính Việt Nam.

---

### Mục 2: Mô tả bài toán (2 slides — Độc lập với phương pháp)

#### Slide 4 — Phát biểu bài toán, Phạm vi & Input/Output
* **Phát biểu ngắn gọn:** Cho Spatial KG $\mathcal{G} = (\mathcal{V}, \mathcal{E}, \mathcal{A}, \mathcal{M})$ và câu hỏi ngôn ngữ tự nhiên $q$ → trả về đáp án chính xác $a$ dựa trên suy luận ngữ nghĩa + hình học không gian.
* **Phạm vi (In-scope vs. Out-of-scope):**
  * *Tập trung:* 6 nhóm câu hỏi (tra cứu, khoảng cách/lân cận, phương hướng/*towards*, tô-pô, đếm/tổng hợp, đa nguồn OSM + Wikipedia) trên tiếng Anh (GS-QA) và tiếng Việt (Việt Nam).
  * *Ngoài phạm vi:* Dẫn đường giao thông real-time, không gian 3D, câu hỏi từ ảnh/video.
* **Input / Output:** Bảng 2 cột gọn: Input (`Question q` + `Spatial KG G`) → Output (5 kiểu: Entity/List, Coordinate, Numeric, Direction, Yes/No).

#### Slide 5 — Sơ đồ & Ví dụ Minh họa Bài toán (Trực quan)
* **Trình bày trực quan (trung tâm slide):** 1 sơ đồ minh họa trực quan (vẽ bằng Draw.io/Figma):
  * *Bên trái:* Hình bản đồ thu nhỏ (3–4 thực thể thực tế ở Việt Nam, ví dụ: Chợ Bến Thành, Dinh Độc Lập, Bệnh viện Đa khoa Sài Gòn, Sông Sài Gòn) chuyển thành các nút & cạnh của **Spatial KG** (kèm icon Point/Polygon + thẻ thuộc tính Wikipedia).
  * *Ở giữa:* 2 hộp câu hỏi ví dụ (1 câu khoảng cách/lân cận + 1 câu đa nguồn phương hướng + thuộc tính Wikipedia).
  * *Bên phải:* Hộp kết quả đầu ra mong muốn rõ ràng (kèm đơn vị km / tên thực thể).

---

### Mục 3: Các hướng tiếp cận / Phương pháp liên quan (3 slides)

#### Slide 6 — Bức tranh 3 hướng tiếp cận chính trong Spatial QA
* **Sơ đồ phân loại (Taxonomy) 3 nhánh:**
  1. **Textual Spatial Reasoning** *(SPARTQA, NAACL 2021)*: Suy luận quan hệ không gian định tính (trái/phải, trên/dưới, RCC-8) từ văn bản mô tả cảnh.
  2. **Semantic Web / GeoSPARQL KGQA** *(YAGO2geo, WorldKG, GeoQA2 / GeoQuestions1089)*: Dịch câu hỏi sang GeoSPARQL chạy trên RDF Triple Store.
  3. **LLM-based Geospatial QA** *(GS-QA, arXiv 2026)*: Dùng LLM (Direct Prompting, RAG, Text-to-SQL) truy vấn trên OSM + Wikipedia.

#### Slide 7 — Phân tích sâu 2 Tài liệu Tham khảo Chính (GS-QA vs. SPARTQA)
* **Bố cục 2 cột so sánh trực diện:**
  * **Cột trái — GS-QA (2026, Trục chính):** 2.800 cặp QA / 28 templates; OSM Mỹ + Wikipedia; đa nguồn (`T7`, `T8`) + vị từ phức tạp (*towards*, khoảng cách, diện tích); đánh giá 9 baseline LLM (Direct/RAG/Text-to-SQL). *Số liệu thật nổi bật:* Direct & RAG chỉ đạt F1 `name` ≈ **0.20–0.23** (sai số khoảng cách/diện tích **78–98%**); Text-to-SQL trên Ministral-14B có tới **49.7% SQL lỗi** (`728` sai cột, `227` ảo giác hàm PostGIS); ngay cả Sonnet 4.6 Text2SQL cũng chỉ đạt F1 = **0.153** ở `T7` (multi-source) và **0.272** ở `T10` (*towards*).
  * **Cột phải — SPARTQA (NAACL 2021, Đối chiếu):** Dữ liệu văn bản dựa trên cảnh NLVR (`SpartQA-Auto` ~53k câu hỏi + `Human`); 4 dạng câu hỏi (`YN, FR, FB, CO`); tiền huấn luyện LM bằng distant supervision. *Hạn chế so với LM08:* Không dùng tọa độ/bản đồ thực tế.

#### Slide 8 — Bảng So sánh Các hướng & Khoảng trống Nghiên cứu
* **Bảng so sánh** (lấy trực tiếp từ Bảng Mục 3 của `01_literature_and_scope.md`): So sánh 3 hướng hiện có theo *Biểu diễn không gian*, *Cơ chế suy luận*, *Ưu điểm*, *Hạn chế*.
* **Hộp nhấn mạnh cuối slide (Research Gap):** Cần một cách tiếp cận vừa **linh hoạt ngôn ngữ như LLM**, vừa **chính xác tuyệt đối về hình học như Spatial Engine**, gọn nhẹ và **hỗ trợ tốt tiếng Việt / dữ liệu Việt Nam**.

---

### Mục 4: Dữ liệu (3 slides)

#### Slide 9 — Bộ dữ liệu chuẩn tham chiếu: GS-QA (2026)
* **Thông tin chuẩn xác:**
  * Nguồn: OpenStreetMap + Wikipedia (Repo: `MajidSas/GS-QA`).
  * Quy mô: 2.800 câu hỏi từ 28 templates; phân bố trên Point, Line, Polygon và nhiều kiểu đáp án.
  * Cấu trúc: Câu hỏi NL + truy vấn SQL chuẩn + đáp án ground truth.
  * Chiến lược sử dụng của nhóm: Chọn **tập con phân tầng (200–250 câu)** chia dev/test để làm chuẩn đối chiếu quốc tế phù hợp tài nguyên miễn phí.
* **Hình ảnh gợi ý:** Biểu đồ nhỏ phân nhóm các loại câu hỏi/đáp án trong GS-QA (ghi rõ nguồn).

#### Slide 10 — Đề xuất Tập dữ liệu Việt Nam (Điểm cộng): `VN-SpatialKGQA` (Trọng tâm giai đoạn 1: TP. Hồ Chí Minh)
* **Lý do xây dựng:** Đáp ứng khoảng trống thiếu benchmark Spatial KGQA tiếng Việt & khai thác thế mạnh crawl/API của nhóm.
* **Thiết kế dữ liệu (mở rộng theo mô-đun):**
  * *Phạm vi giai đoạn 1:* **TP. Hồ Chí Minh** (khu vực trung tâm giàu dữ liệu OSM & Wikipedia nhất Việt Nam; thiết kế pipeline tổng quát để mở rộng sang Hà Nội / các tỉnh thành khác ở giai đoạn sau).
  * *Nguồn mở:* OpenStreetMap (Overpass API) + Wikipedia/Wikidata tiếng Việt.
  * *Quy mô thực tế hiện có (`v1.1` đã làm sạch):* Spatial KG TP.HCM gồm **127 thực thể đa hình học** (`95` POI nội thành khớp 100% với `13` Polygon quận + `19` tuyến đường/sông lớn gồm Nguyễn Huệ, Lê Lợi, Đồng Khởi, Sông Sài Gòn, Kênh Nhiêu Lộc...), **1.454 cạnh quan hệ không gian** (`within=95`, `intersects=39`, `near=1.320`) và **232 cặp QA tiếng Việt** (16 nhóm vị từ, chia `dev=57 / test=175`).
  * *Ví dụ thực tế:* Trình chiếu mẫu nút Spatial KG thật (`data/vn_spatial_kg/hcmc_spatial_kg.json`) + cặp câu hỏi–đáp án kiểm chuẩn từ `vn_hcmc_qa_v1.json`.

#### Slide 11 — Đặc điểm, Tiền xử lý & Thách thức chất lượng dữ liệu *(Bằng chứng thực tế từ quá trình làm sạch TP.HCM)*
* **4 thách thức thực tế đã trực tiếp phát hiện & xử lý bằng quy tắc minh bạch (`cleaning_rules`):**
  1. **Nhiễu & bản ghi đóng cửa/sai loại trên Wikidata/OSM:** Đã lọc bỏ **11 thực thể nhiễu** (ví dụ `Roller Coaster`, `Saigon Water Park` đã đóng cửa, `Hanoi International American Hospital`, thẩm mỹ viện tư nhân) và **7 POI ngoài ranh giới 13 quận nội thành** để bảo đảm đồng bộ `within = 95/95`.
  2. **Sai tọa độ Wikidata & trùng tên đường ngoại thành:** Phát hiện tọa độ `Đại học RMIT Việt Nam` trên Wikidata bị làm tròn lệch sang Quận 8 (`10.750, 106.667`) → hiệu chỉnh về Quận 7 (`10.7294, 106.6939`); dùng bộ lọc `viewbox + bounded=1` trên Nominatim để tránh lấy nhầm đường trùng tên ở khu vực ngoại thành.
  3. **Biến thể ngôn ngữ & tên tiếng Việt:** Chuẩn hóa **7 tên tiếng Việt** (ví dụ `FV Hospital` → `Bệnh viện FV`, `Bitexco Financial Tower` → `Tháp Tài chính Bitexco`) nhưng giữ nguyên tên tiếng Anh & không dấu trong `aliases` để kiểm thử năng lực Entity Grounding.
  4. **Kiểm soát chất lượng QA:** Đáp án hình học tính tất định bằng thuật toán chuẩn (Haversine, góc phương vị, Point-in-Polygon) kết hợp kiểm duyệt chéo 2 thành viên.

---

### Mục 5: Mô hình / Phương pháp dự kiến (3 slides)

#### Slide 12 — Tổng quan Các Baseline So sánh
* Trình bày ngắn gọn **3 Baseline** nhóm sẽ cài đặt (kế thừa thiết lập của GS-QA, chạy trên LLM API miễn phí):
  1. **Direct LLM (Zero-shot / Few-shot):** Kiểm tra giới hạn kiến thức nội tại & ảo giác không gian.
  2. **Text-based KG-RAG:** Truy xuất văn bản mô tả thực thể + Wikipedia đưa vào ngữ cảnh LLM.
  3. **LLM Text-to-Query:** LLM sinh truy vấn trực tiếp lên dữ liệu không gian (không có bước phân rã & chuẩn hóa tiếng Việt).

#### Slide 13 — Phương pháp đề xuất dự kiến: Neuro-Symbolic Spatial KGQA *(Ưu tiên #1)*
* **Trọng tâm slide là Sơ đồ Kiến trúc 4 bước** (vẽ sạch, rõ luồng dữ liệu — ghi chú đây là phương án ưu tiên dự kiến, có thể tinh chỉnh hoặc kết hợp Agentic Tool-Calling sau góp ý Seminar):
  1. **Structured Query Decomposer (LLM):** Phân rã câu hỏi thành kế hoạch JSON (thực thể, vị từ không gian, điều kiện ngữ nghĩa, kiểu đầu ra).
  2. **Vietnamese-aware Entity Grounding & Subgraph Retrieval:** Chuẩn hóa tên/bí danh tiếng Việt và trích tiểu đồ thị không gian.
  3. **Deterministic Spatial Engine (Python / Shapely / GeoPandas):** Tính chính xác khoảng cách, góc phương vị, tô-pô, đếm/tổng hợp + lọc thuộc tính Wikipedia.
  4. **Answer Synthesizer & Self-Verifier:** Kiểm tra kết quả trung gian & tổng hợp câu trả lời cuối.

#### Slide 14 — Điểm khác biệt so với Hệ thống Tham khảo & Tính khả thi
* **Bảng đối chiếu ngắn:** *GS-QA Baselines* vs. *Đề xuất LM08*:
  * Tách rạch ròi suy luận ngôn ngữ (LLM) khỏi tính toán hình học (Python tất định) → triệt tiêu lỗi tính khoảng cách/góc.
  * Tích hợp Entity Grounding chuyên biệt cho địa danh tiếng Việt.
  * **100% tài nguyên miễn phí:** Chạy nhẹ trên CPU Python + API LLM free tier (Gemini Flash, Groq Llama/Qwen) có cơ chế cache JSONL.

---

### Mục 6 & 7: Kế hoạch Thực nghiệm, Đánh giá & Phân tích (2 slides)

#### Slide 15 — Kế hoạch Thực nghiệm & Bộ Độ đo Đánh giá
* **Bảng độ đo theo từng kiểu đầu ra** (trả lời rõ: *dùng độ đo nào, đo khía cạnh gì, tại sao chọn*):
  * *Thực thể / Danh sách / Đếm:* **Exact Match (EM)**, **Set F1 / Token F1** (đo độ chính xác trích xuất & đầy đủ tập kết quả).
  * *Số học (khoảng cách, diện tích, độ dài):* **MAPE (Relative Error)** & **Accuracy@5%/10%** (đo độ lệch tương đối có ý nghĩa thực tế hơn EM tuyệt đối).
  * *Phương hướng:* **Exact Direction Accuracy (8 hướng)** & **Mean Angular Error (°)** (kế thừa từ GS-QA).
  * *Bổ sung (nếu câu trả lời mở):* **LLM-as-a-judge** với rubric 3 mức (Đúng / Đúng một phần / Sai) được kiểm chứng lại trên mẫu thủ công.
* **Ma trận so sánh:** 4 phương pháp (3 Baseline + Đề xuất) × 2 tập dữ liệu (GS-QA subset + `VN-SpatialKGQA`) × 2 backbone LLM miễn phí.

#### Slide 16 — Kế hoạch Phân tích Kết quả (Định lượng & Định tính)
* **Phân tích Định lượng:**
  * So sánh tổng thể & phân rã theo **6 nhóm vị từ không gian** (chứng minh cải thiện rõ nhất ở nhóm khoảng cách, hướng và đa nguồn).
  * **Ablation Study:** Đánh giá tác động khi tắt từng module (*Entity Grounding tiếng Việt*, *Deterministic Spatial Engine*, *Self-Verifier*).
* **Phân tích Định tính (Error Analysis):**
  * Kiểm tra thủ công 50–100 mẫu lỗi, phân nhóm nguyên nhân: *(1) Lỗi liên kết thực thể, (2) Lỗi phân rã vị từ, (3) Lỗi thiếu dữ liệu OSM/Wikipedia, (4) Lỗi đa nguồn*.
  * Trình bày các *case study* minh họa nơi phương pháp đề xuất sửa được lỗi của Baseline và các ca khó vẫn còn thất bại.

---

### Mục 8 & 9: Hướng phát triển & Tài liệu tham khảo (3 slides)

#### Slide 17 — Hướng phát triển dự kiến
* **4 hướng mở rộng có cơ sở:**
  1. *Dữ liệu:* Mở rộng `VN-SpatialKGQA` sang nhiều tỉnh/thành Việt Nam và bổ sung câu hỏi đa bước (multi-hop).
  2. *Mô hình:* Tích hợp cơ chế tự sửa kế hoạch (iterative planning / agentic reflection) khi truy vấn trả về rỗng.
  3. *Đánh giá:* Bổ sung kiểm thử độ bền (robustness) với câu hỏi có lỗi chính tả/tiếng Việt không dấu (lấy cảm hứng từ `GeoQuestions_w`).
  4. *Ứng dụng:* Đóng gói giao diện hỏi đáp kèm bản đồ trực quan hóa kết quả (Interactive Map QA).

#### Slide 18–19 — Tài liệu Tham khảo (References)
* Liệt kê đầy đủ, chuẩn trích dẫn học thuật:
  1. Saeedan, M., Rashid, M. S., Eldawy, A., & Hristidis, V. (2026). *GS-QA: A Benchmark for Geospatial Question Answering*. arXiv:2605.22811v1. (Code: `github.com/MajidSas/GS-QA`)
  2. Mirzaee, R., Faghihi, H. R., Ning, Q., & Kordjamshidi, P. (2021). *SPARTQA: A Textual Question Answering Benchmark for Spatial Reasoning*. NAACL-HLT 2021.
  3. Kefalidis, S. A., et al. *GeoQuestions1089 / GeoQA2* (Geospatial QA over YAGO2geo).
  4. Dsouza, A., et al. *WorldKG: A World-Scale Geographic Knowledge Graph*.
  5. Nguồn dữ liệu & công cụ: OpenStreetMap (Overpass API), Wikipedia/Wikidata, GeoPandas/Shapely, ACL Style Files.

---

## Phụ lục: 5 Câu hỏi Phản biện Dự kiến từ Giảng viên (Chuẩn bị trước lúc Seminar)

1. **“Tên đề tài là *Spatial Knowledge Graphs*, sao dữ liệu GS-QA lại dùng Spatial DB (OSM)?”**
   * *Cách trả lời:* Nhóm biểu diễn thực thể OSM + thuộc tính/liên kết Wikipedia thành **Spatial Knowledge Graph** tường minh $\mathcal{G}=(\mathcal{V},\mathcal{E},\mathcal{A},\mathcal{M})$ (tương tự triết lý WorldKG/YAGO2geo), nên giải quyết đúng bài toán Spatial KGQA trong khi vẫn tận dụng được benchmark hiện đại nhất (GS-QA 2026) để so sánh công bằng.
2. **“Tại sao không chọn hướng SPARTQA làm trục chính?”**
   * *Cách trả lời:* SPARTQA tập trung suy luận không gian định tính trên đoạn văn mô tả khối hình tổng hợp, không có tọa độ/hình học thực tế và không tự nhiên để mở rộng dữ liệu Việt Nam; nhóm vẫn đưa SPARTQA vào đối chiếu trong *Related Work*.
3. **“Làm sao đảm bảo đáp án tập `VN-SpatialKGQA` tự xây không bị sai?”**
   * *Cách trả lời:* Đáp án hình học (khoảng cách, góc phương vị, tô-pô, đếm) được tính bằng thuật toán chuẩn xác (geodesic/Shapely) trực tiếp trên dữ liệu gốc, sau đó 2 thành viên kiểm duyệt chéo thủ công để loại bỏ câu hỏi mơ hồ hoặc lỗi gắn nhãn OSM.
4. **“Phương pháp đề xuất của nhóm có điểm gì khác so với Text-to-SQL trong GS-QA?”**
   * *Cách trả lời:* Text-to-SQL bắt LLM sinh thẳng cú pháp truy vấn dài (dễ sai tên cột, sai hàm hình học, sai tên địa danh tiếng Việt). Phương pháp Neuro-Symbolic tách thành kế hoạch JSON gọn + bước Entity Grounding xử lý tiếng Việt + hàm hình học Python chuẩn xác + tự kiểm tra kết quả trung gian.
5. **“Không có GPU trả phí thì có chạy kịp toàn bộ thực nghiệm không?”**
   * *Cách trả lời:* Hoàn toàn kịp vì phần Spatial KG/hình học chạy CPU Python rất nhẹ, còn phần LLM dùng tập đánh giá phân tầng (~200–250 câu/tập) kết hợp API free tier (Gemini Flash, Groq) có cơ chế lưu cache từng câu để tránh gọi lặp lại.
