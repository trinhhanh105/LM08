# Kế hoạch Tổng thể Thực hiện Đồ án LM08

> **Đề tài:** Research on Question Answering Methods over Spatial Knowledge Graphs  
> **Nhóm thực hiện:** 2 thành viên ([info.txt](../info.txt))  
> **Ràng buộc cốt lõi:** Seminar gấp (1–2 tuần) • 100% tài nguyên miễn phí • Nhắm điểm cao (9–10) & điểm cộng dữ liệu Việt Nam/tiếng Việt • Thế mạnh chính: Python, xử lý dữ liệu, crawl/API.

---

## 1. So sánh 3 hướng tiếp cận & Đề xuất lựa chọn

Vì tên đề tài là **Spatial Knowledge Graphs QA**, trong khi 2 tài liệu tham khảo đại diện cho hai góc nhìn khác nhau ([GS-QA 2026](https://arxiv.org/pdf/2605.22811v1) và [SPARTQA 2021](https://aclanthology.org/2021.naacl-main.364/)), nhóm cần chọn **1 trục chính rõ ràng** trước khi làm Seminar để tránh loãng phạm vi.

| Tiêu chí | Hướng 1: Geospatial KGQA *(Khuyến nghị)* | Hướng 2: Textual Spatial Reasoning (SPARTQA) | Hướng 3: Semantic Web GeoSPARQL thuần (YAGO2geo / GeoQA2) |
| :--- | :--- | :--- | :--- |
| **Bản chất** | Xây/dùng đồ thị tri thức địa lý (OSM + Wikipedia/Wikidata) có tọa độ/hình học & quan hệ không gian, kết hợp LLM + phép toán không gian (theo tinh thần GS-QA 2026). | Trích xuất đồ thị quan hệ không gian định tính (trái/phải, trên/dưới, trong/ngoài) từ đoạn văn bản rồi suy luận trả lời câu hỏi. | Dịch câu hỏi tự nhiên sang truy vấn GeoSPARQL chạy trên RDF Triple Store (GraphDB, Fuseki). |
| **Độ khớp với thế mạnh nhóm (Python, Crawl/API)** | **Rất cao.** Dùng Overpass API (OSM), Wikipedia/Wikidata API, Python (`shapely`, `geopandas`, `networkx`, SQLite/JSON). | **Trung bình.** Ít dùng thế mạnh crawl/API; bản gốc thiên về fine-tuning LM trên GPU. | **Thấp.** Đường cong học tập nặng (RDF, OWL, GeoSPARQL, cài server triple store). |
| **Khả năng ăn điểm cộng Việt Nam / Tiếng Việt** | **Xuất sắc & rất tự nhiên.** Xây dựng Spatial KG + câu hỏi về địa lý/địa danh Việt Nam (TP.HCM, Hà Nội, tỉnh thành, sông, POI...). | **Thấp.** Chủ yếu là dịch các câu mô tả khối hình tổng hợp sang tiếng Việt, ít giá trị thực tiễn. | **Thấp–Trung bình.** YAGO2geo phủ dữ liệu Việt Nam yếu, khó tự mở rộng chuẩn RDF. |
| **Tính khả thi trên 100% tài nguyên miễn phí** | **Rất cao.** Đồ thị & hình học chạy nhẹ trên CPU Python; suy luận dùng LLM API miễn phí (Gemini Flash, Groq...). | **Trung bình.** Nếu chỉ prompt LLM thì dễ, nhưng khó tạo điểm mới kỹ thuật sâu nếu không fine-tune. | **Trung bình.** Tốn công dựng hạ tầng triple store và debug truy vấn GeoSPARQL. |
| **Tiềm năng đạt 9–10 (có cải tiến ở Mục 8)** | **Rất cao.** Bài GS-QA (2026) chỉ ra điểm yếu rõ rệt của LLM với vị từ không gian, đầu ra số và suy luận đa nguồn → rất dễ thiết kế cải tiến Neuro-Symbolic thuyết phục. | **Trung bình.** Khó nổi bật về tính mới so với bài 2021 nếu không huấn luyện mô hình mới. | **Cao nếu kịp**, nhưng rủi ro trễ tiến độ Seminar (1–2 tuần) rất lớn. |

> [!TIP]
> **Khuyến nghị chốt hướng:** Chọn **Hướng 1 (Geospatial Knowledge Graph QA)** làm trục chính.
> - **GS-QA (2026)** đóng vai trò tài liệu nền tảng cho bài toán, phân loại vị từ không gian, độ đo đặc thù và các baseline LLM.
> - **Khái niệm Spatial KG (WorldKG / YAGO2geo)** giúp nhóm chuẩn hóa cách biểu diễn dữ liệu thành *đồ thị tri thức không gian thực thụ* (thực thể, thuộc tính ngữ nghĩa, hình học và quan hệ không gian), bám sát tên đề tài `LM08`.
> - **SPARTQA (2021)** được đưa vào mục *Related Work* như nhánh đối chiếu (suy luận không gian định tính trên văn bản so với không gian địa lý có cấu trúc).

---

## 2. Thiết kế đề tài nhắm mục tiêu 9–10 (100% Miễn phí)

### A. Chiến lược Dữ liệu (Chuẩn hóa + Điểm cộng Việt Nam)
Để vừa đảm bảo tính khách quan khoa học, vừa đạt điểm cộng từ giảng viên và vẫn kịp chạy trên API miễn phí:
1. **Tập chuẩn quốc tế (English — tham chiếu từ GS-QA):** Lấy một tập con phân tầng (*stratified subset*, khoảng **200–250 câu hỏi**) từ benchmark **GS-QA** phủ đủ các nhóm khó (vị từ khoảng cách, phương hướng, lọc theo hướng *towards*, tổng hợp diện tích/đếm, và câu hỏi đa nguồn OSM + Wikipedia).
2. **Tập dữ liệu đóng góp lấy điểm cộng (`VN-SpatialKGQA` — Tiếng Việt / Việt Nam):**
   - **Phạm vi địa lý gọn & giàu dữ liệu:** Chọn **1 khu vực trọng điểm** (ví dụ: *TP. Hồ Chí Minh* hoặc *Hà Nội*, hoặc *hệ thống tỉnh thành + địa danh/sông/di tích lớn Việt Nam*) để tránh dữ liệu OSM bị thiếu rải rác ở vùng sâu.
   - **Cấu trúc Spatial KG nhẹ:** Thu thập bằng Python từ **OpenStreetMap (Overpass API)** kết hợp **Wikipedia / Wikidata tiếng Việt** → biểu diễn dưới dạng đồ thị (`nodes` mang hình học Point/Line/Polygon + thuộc tính ngữ nghĩa Wikipedia; `edges` mang quan hệ không gian như `within`, `adjacent_to`, `intersects`, `near` và quan hệ ngữ nghĩa).
   - **Bộ câu hỏi–đáp án:** Khoảng **200–300 câu hỏi tiếng Việt** phân theo 5–6 nhóm (tra cứu thuộc tính, lân cận/khoảng cách, phương hướng, tô-pô trong/giao nhau, đếm/tổng hợp, và suy luận đa nguồn OSM + Wikipedia). Đáp án gốc (*ground truth*) được tính tự động chính xác từ dữ liệu hình học + **kiểm duyệt chéo thủ công** bởi 2 thành viên.

### B. Hệ thống Baseline & Phương pháp đề xuất (Đáp ứng Mục 3, 4 & 8)
```mermaid
flowchart LR
    Q["Natural Language Question"] --> P["1. LLM Planner & Decomposer"]
    P --> L["2. Entity Linker & Spatial Subgraph Retriever"]
    L --> S["3. Deterministic Spatial Engine (Python/Shapely)"]
    L --> W["3b. Semantic Context (Wikipedia/KG Attributes)"]
    S --> A["4. Answer Synthesizer & Self-Verifier"]
    W --> A
```

* **3 Baseline so sánh (kế thừa thiết lập từ GS-QA):**
  1. **Direct LLM (Zero-shot / Few-shot):** Hỏi trực tiếp LLM miễn phí (đo kiến thức địa lý nội tại và mức độ ảo giác không gian).
  2. **Text-based KG-RAG:** Truy xuất thông tin dạng văn bản của các thực thể liên quan (thuộc tính + đoạn Wikipedia) rồi đưa vào prompt của LLM.
  3. **LLM Direct Query Generation (Text-to-Query / Spatial SQL):** Cho LLM sinh trực tiếp câu truy vấn trên dữ liệu không gian (không có bước phân rã/chuẩn hóa và sửa lỗi).
* **Phương pháp đề xuất (cho Mục 8 báo cáo — *Neuro-Symbolic Spatial KGQA*):**
  * **Ý tưởng cốt lõi:** Giải quyết điểm yếu lớn nhất mà GS-QA phát hiện (LLM rất kém khi tự ước lượng khoảng cách, góc phương vị, vị từ *towards* và kết hợp nhiều nguồn).
  * **4 bước gọn nhẹ bằng Python:**
    1. *Structured Decomposition:* LLM phân rã câu hỏi thành kế hoạch JSON có cấu trúc (thực thể, phép toán không gian, ràng buộc ngữ nghĩa, kiểu đầu ra).
    2. *Bilingual/Vietnamese-aware Entity Grounding:* So khớp mờ (*fuzzy/embedding matching*) có xử lý dấu tiếng Việt và bí danh địa danh (*TP.HCM / Sài Gòn / Hồ Chí Minh*) để trích xuất đúng tiểu đồ thị không gian.
    3. *Deterministic Spatial Execution:* Thực thi phép toán không gian (khoảng cách Haversine/geodesic, góc phương vị/bearing, tô-pô `within/intersects`, đếm/tổng hợp) hoàn toàn bằng code Python (`Shapely`/`GeoPandas`) trên Spatial KG, kết hợp lọc thuộc tính từ Wikipedia khi là câu hỏi đa nguồn.
    4. *Verification & Fallback:* Kiểm tra tính hợp lệ của kết quả trung gian (ví dụ kết quả rỗng hoặc lệch kiểu dữ liệu) trước khi tổng hợp câu trả lời cuối cùng.
* **Ablation Study (để phần Phân tích định lượng đạt điểm tối đa):**
  * Bật/tắt bước *Entity Grounding* tiếng Việt; bật/tắt *Deterministic Spatial Engine*; so sánh trên **2 backbone LLM miễn phí khác nhau** (ví dụ: *Gemini Flash* trên Google AI Studio vs. *Llama-3.3-70B / Qwen* trên Groq).

### C. Bộ độ đo đánh giá (Metrics)
* **Đáp án dạng thực thể / danh sách / đếm:** Exact Match (EM), Token F1 / Set F1.
* **Đáp án dạng số (khoảng cách, diện tích, độ dài):** Relative Error (MAPE) và Accuracy@tolerance (ví dụ sai số ≤ 5% và ≤ 10%).
* **Đáp án dạng phương hướng:** Exact Direction Accuracy (8 hướng) và Mean Angular Error (độ).
* **Phân tích định tính & Error Analysis:** Phân loại lỗi thành nhóm cụ thể (lỗi nhận diện/liên kết thực thể, lỗi hiểu vị từ không gian, lỗi tính toán số/góc, lỗi thiếu dữ liệu OSM/Wikipedia, lỗi tổng hợp đa nguồn) kèm ví dụ đúng/sai tiêu biểu.

### D. Công cụ 100% Miễn phí (Khớp thế mạnh Python + API)
* **Xây Spatial KG & tính toán hình học:** Python, `requests`, Overpass API (OSM), Wikipedia/Wikidata API, `geopandas`, `shapely`, `networkx`, `duckdb` hoặc `sqlite3`.
* **LLM API miễn phí:** Google AI Studio (Gemini Flash free tier), Groq API (Llama / Qwen free tier), dự phòng Kaggle/Colab Free (T4 GPU) cho embedding hoặc mô hình nhỏ nếu cần.
* **Báo cáo & Slide:** Overleaf Free (template chính thức `acl-style-files`), Mermaid/Draw.io/Canva (vẽ sơ đồ kiến trúc và bản đồ minh họa).

---

## 3. Lộ trình 2 Giai đoạn

### Giai đoạn 1: Chuẩn bị Seminar (Gấp: 1–2 tuần)
> [!IMPORTANT]
> Theo [LM-code_requirements.pdf](../LM-code_requirements.pdf), Seminar **không bắt buộc có kết quả thực nghiệm cuối cùng**, giới hạn **tối đa 20 slide** (gồm slide tiêu đề và tài liệu tham khảo), ưu tiên sơ đồ/bảng so sánh thay vì nhồi chữ.

| Mốc thời gian | Công việc trọng tâm | Đầu ra (Deliverable) |
| :--- | :--- | :--- |
| **Ngày 1–2** | Chốt phạm vi bài toán (Hướng 1); đọc sâu GS-QA (2026) và đọc nắm ý chính SPARTQA (2021) + 1–2 bài nền về Spatial KG (WorldKG / GeoQA2). | Tài liệu tóm tắt 1 trang: Phạm vi, định nghĩa Input/Output, bảng so sánh phương pháp. |
| **Ngày 3–5** | Tải & khảo sát cấu trúc dữ liệu GS-QA; viết script Python prototype nhỏ lấy ~15–20 thực thể Việt Nam từ OSM + Wikipedia để tạo **ví dụ minh họa thật** và **sơ đồ Spatial KG thật** (cộng điểm ấn tượng mạnh khi thuyết trình). | 1 mini-sample dữ liệu + 1–2 sơ đồ trực quan (bản đồ → Spatial KG → Input/Output). |
| **Ngày 6–8** | Thiết kế chi tiết: kiến trúc pipeline đề xuất, danh sách 3 baseline, bảng độ đo đánh giá, kế hoạch phân tích định lượng/định tính và hướng phát triển. | Dàn ý nội dung chi tiết cho từng slide (18–20 slide). |
| **Ngày 9–11** | Thiết kế slide trực quan (tối đa 20 slide), phân vai thuyết trình cho 2 thành viên, tổng duyệt thời gian & chuẩn bị trả lời câu hỏi phản biện từ giảng viên. | Bộ slide hoàn chỉnh (PDF/PPTX) sẵn sàng báo cáo. |

#### Gợi ý khung phân bổ chuẩn 19 slide (khớp 1–1 với 9 mục yêu cầu Seminar)
1. **Slide 1:** Tiêu đề đề tài LM08, thông tin 2 thành viên.
2. **Slide 2–3:** *Giới thiệu & Động lực* (bối cảnh, vì sao LLM thường thất bại với câu hỏi không gian, ứng dụng thực tế — dùng hình/ví dụ thực tế).
3. **Slide 4–5:** *Mô tả bài toán* (phát biểu, phạm vi trong/ngoài, input/output, ví dụ cụ thể + sơ đồ trực quan độc lập với phương pháp).
4. **Slide 6–8:** *Các hướng tiếp cận liên quan* (bức tranh 3 hướng: Geospatial DB/LLM như GS-QA, Textual Spatial Reasoning như SPARTQA, Semantic Web GeoSPARQL; bảng so sánh ưu/nhược điểm).
5. **Slide 9–11:** *Dữ liệu* (phân tích GS-QA: nguồn, quy mô, cấu trúc, thách thức + đề xuất mở rộng dữ liệu `VN-SpatialKGQA` tiếng Việt để lấy điểm cộng, kèm ví dụ mẫu).
6. **Slide 12–14:** *Mô hình / Phương pháp dự kiến* (sơ đồ kiến trúc pipeline đề xuất + 3 baseline so sánh + điểm khác biệt chính).
7. **Slide 15:** *Kế hoạch thực nghiệm & Đánh giá* (bảng các độ đo tự động theo từng loại đáp án + lý do chọn).
8. **Slide 16:** *Kế hoạch phân tích kết quả* (kế hoạch bảng định lượng/ablation + khung phân loại lỗi định tính).
9. **Slide 17:** *Hướng phát triển dự kiến* (mở rộng dữ liệu Việt Nam, cải thiện suy luận đa bước, ứng dụng thực tế).
10. **Slide 18–19:** *Tài liệu tham khảo* (trích dẫn đầy đủ bài báo, dataset, công cụ, nguồn hình ảnh).

---

### Giai đoạn 2: Thực nghiệm, Phân tích & Viết ACL Short Paper (Sau Seminar → Hạn cuối kỳ)

| Giai đoạn con | Thời lượng ước tính | Công việc trọng tâm |
| :--- | :--- | :--- |
| **2A. Hoàn thiện Dữ liệu & Spatial KG** | 1–1.5 tuần | Tiếp thu góp ý Seminar; hoàn thiện script xây dựng Spatial KG Việt Nam; sinh và kiểm duyệt chéo 200–300 câu hỏi `VN-SpatialKGQA`; chuẩn bị tập con 200–250 câu GS-QA (có chia dev/test rõ ràng để tune prompt trên dev, tránh data leakage). |
| **2B. Cài đặt & Chạy Thực nghiệm** | 1.5–2 tuần | Cài đặt 3 baseline + phương pháp đề xuất (có cơ chế **cache kết quả JSONL** sau từng câu để không tốn lại quota API miễn phí); chạy thực nghiệm trên cả 2 tập dữ liệu và chạy Ablation Study + so sánh 2 backbone LLM miễn phí. |
| **2C. Đánh giá & Phân tích sâu** | 1 tuần | Tính toàn bộ bảng độ đo định lượng (theo từng loại vị từ & kiểu đầu ra); chọn 50–100 ca lỗi để làm *Error Analysis* định tính; vẽ biểu đồ so sánh và sơ đồ ví dụ đúng/sai rõ ràng. |
| **2D. Viết báo cáo ACL & Đóng gói** | 1 tuần cuối | Viết **ACL Short Paper tiếng Anh (tối đa 4 trang nội dung chính)**, đưa prompt và ví dụ dài sang Appendix; kiểm tra tuyệt đối không vi phạm format ACL; dọn sạch code + data + notebook + `README.md`, nén upload Google Drive, gắn link vào Mục 9 và kiểm tra quyền truy cập. |

#### Gợi ý ngân sách độ dài cho ACL Short Paper (4 trang chuẩn 2 cột)
* `Abstract` + `1. Introduction`: ~0.65 trang
* `2. Problem Description`: ~0.45 trang (có 1 sơ đồ minh họa gọn, sắc nét)
* `3. Related Work`: ~0.30 trang (cô đọng, không kể lể dài dòng)
* `4. Method`: ~0.80 trang (có sơ đồ kiến trúc pipeline đề xuất)
* `5. Experimental Setup`: ~0.50 trang (tóm tắt 2 dataset, baselines, metrics)
* `6. Results and Analysis`: ~0.95 trang (**ưu tiên không gian lớn nhất**: bảng định lượng + ablation + phân tích lỗi định tính & nguyên nhân)
* `7. Conclusion & Future Work` + `8. Summarization of Proposed Method` + `9. Data, Source Code and Notebook`: ~0.35 trang
* `References` & `Appendix`: Không tính vào giới hạn 4 trang.

---

## 4. Phân công công việc cho nhóm 2 thành viên

Để tối ưu hiệu suất và tránh phụ thuộc chéo, nhóm nên chia theo mô hình **1 người chịu trách nhiệm chính (Owner) – 1 người kiểm duyệt (Reviewer)**:

* **Thành viên A — Phụ trách Dữ liệu, Spatial KG & Bộ Đánh giá:**
  * Khảo sát tập GS-QA; viết pipeline Python crawl OSM + Wikipedia/Wikidata và dựng Spatial KG Việt Nam.
  * Thiết kế bộ câu hỏi `VN-SpatialKGQA` và kiểm chuẩn dữ liệu hình học.
  * Cài đặt module chấm điểm tự động (EM, F1, Distance Error, Angular Error) và vẽ biểu đồ/bản đồ minh họa.
  * Viết chính các phần: *Problem Description*, *Data & Experimental Setup*, và phụ trách đóng gói Google Drive (*Mục 9*).
* **Thành viên B — Phụ trách Mô hình, Pipeline & Phân tích Thực nghiệm:**
  * Nghiên cứu sâu kiến trúc GS-QA & các phương pháp Spatial KGQA; thiết kế prompt/pipeline cho 3 baseline và phương pháp đề xuất (*Neuro-Symbolic Spatial KGQA*).
  * Quản lý gọi LLM API miễn phí (có caching/retry), chạy toàn bộ thực nghiệm và Ablation Study.
  * Thực hiện tổng hợp bảng kết quả, bóc tách ca lỗi (*Error Analysis*) và giải thích nguyên nhân.
  * Viết chính các phần: *Related Work*, *Method*, *Results & Analysis*, và *Summarization of Proposed Method (Mục 8)*.
* **Hai thành viên cùng phối hợp:**
  * Chốt phạm vi bài toán & khu vực dữ liệu Việt Nam; kiểm duyệt chéo chất lượng câu hỏi/đáp án `VN-SpatialKGQA`; chia đôi slide Seminar và tập thuyết trình; cùng viết *Abstract / Introduction / Conclusion* và rà soát tiếng Anh + chuẩn định dạng ACL 4 trang.

---

## 5. Quản trị rủi ro chính (Free Tier & Tiến độ gấp)

1. **Hết hạn mức (Rate-limit) API miễn phí:** Thiết kế ngay từ đầu cơ chế lưu log `JSONL` sau mỗi câu hỏi (resume được nếu ngắt giữa chừng), thêm `sleep`/exponential backoff, và giữ kích thước tập đánh giá vừa phải (~200–250 câu/tập) để chạy lặp lại ablation dễ dàng.
2. **Dữ liệu OSM ở Việt Nam thiếu thuộc tính hoặc đặt tên không đồng nhất:** Giới hạn phạm vi ở 1 đô thị lớn (TP.HCM hoặc Hà Nội) nơi OSM & Wikipedia dày đặc; đồng thời ghi nhận thẳng các thiếu sót dữ liệu này vào mục *Data Quality* và *Error Analysis* (biến hạn chế thành điểm cộng phân tích).
3. **Chưa quen LaTeX / ACL Template:** Khởi tạo dự án Overleaf với template ACL sớm ngay từ đầu Giai đoạn 2 (không đợi tuần cuối mới chuyển từ Word sang LaTeX để tránh vỡ bố cục 4 trang).
4. **Rủi ro quá tải trong 1–2 tuần trước Seminar:** Tập trung tuyệt đối vào **hiểu đúng bài toán + sơ đồ minh họa đẹp + đề xuất phương pháp và kế hoạch đánh giá rõ ràng**; chỉ làm mini-prototype dữ liệu (~15–20 thực thể) để lấy ví dụ thật đưa lên slide, chưa vội code full hệ thống trước Seminar.
