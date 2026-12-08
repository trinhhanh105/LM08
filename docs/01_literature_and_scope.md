# LM08 — Tổng hợp Tài liệu Tham khảo & Định nghĩa Phạm vi Bài toán (Ngày 1–2)

> **Đề tài:** Research on Question Answering Methods over Spatial Knowledge Graphs
> **Hướng bài toán chính (Đã chốt):** **Hướng 1 — Geospatial Knowledge Graph Question Answering (Geospatial KGQA)** kết hợp benchmark chuẩn **GS-QA (2026)** và mở rộng tập dữ liệu **Việt Nam / Tiếng Việt (`VN-SpatialKGQA` — triển khai TP. Hồ Chí Minh trước, thiết kế mở rộng sang Hà Nội và các tỉnh/thành khác sau)**.
> **Các hướng bảo lưu (để so sánh & dự phòng chuyển hướng sau Seminar):** Hướng 2 (*Textual Spatial Reasoning — SPARTQA*) và Hướng 3 (*Semantic Web GeoSPARQL — YAGO2geo / GeoQA2*).
> **Phương pháp cụ thể trong Hướng 1:** Đang ở trạng thái *Dự kiến* (chưa khóa cứng — xem Mục 3.2).

---

## 1. Mô tả Bài toán Độc lập (Problem Description)

*(Thiết kế theo đúng yêu cầu Phần I.1 & Phần II.2 của `LM-code_requirements.pdf`: người đọc/người nghe hiểu trọn vẹn bài toán mà chưa cần biết phương pháp hay đọc bài báo gốc.)*

### 1.1. Phát biểu bài toán (Problem Statement)

Cho một **Đồ thị Tri thức Không gian (Spatial Knowledge Graph — SKG)** $\mathcal{G} = (\mathcal{V}, \mathcal{E}, \mathcal{A}, \mathcal{M})$ và một câu hỏi ngôn ngữ tự nhiên $q$, bài toán **Spatial KGQA** yêu cầu xây dựng hệ thống trả về câu trả lời chính xác $a$ bằng cách kết hợp suy luận ngữ nghĩa trên tri thức thực thể với tính toán/suy luận các quan hệ không gian.

Trong đó:

* $\mathcal{V}$: Tập các thực thể địa lý (địa danh, quận/huyện, sông, công viên, bệnh viện, trường đại học...).
* $\mathcal{A}$: Tập các thuộc tính ngữ nghĩa của thực thể (tên, tên gọi khác, loại hình, dân số, lịch sử/mô tả từ Wikipedia/Wikidata).
* $\mathcal{M}$: Tập biểu diễn hình học gắn với từng thực thể (Point — điểm tọa độ, LineString — tuyến đường/sông, Polygon/MultiPolygon — ranh giới vùng).
* $\mathcal{E}$: Tập các cạnh biểu diễn quan hệ ngữ nghĩa (`located_in`, `type_of`, `part_of`) và quan hệ không gian (tô-pô như `within`, `intersects`, `adjacent_to`; khoảng cách `near`; phương hướng `north_of`, `towards`).

### 1.2. Phạm vi bài toán (Scope)

* **Trong phạm vi (In-scope):**
  1. Hỏi đáp trên đồ thị tri thức địa không gian tích hợp **dữ liệu không gian có cấu trúc (OpenStreetMap)** và **tri thức ngữ nghĩa (Wikipedia/Wikidata)**.
  2. 6 nhóm truy vấn không gian chính:
     * *Tra cứu thuộc tính / định vị thực thể* (Entity & Location lookup)
     * *Quan hệ khoảng cách & lân cận* (Distance, Nearest neighbor, Within radius)
     * *Quan hệ phương hướng & lọc theo hướng* (Cardinal direction: Bắc/Nam/Đông/Tây..., *towards* filtering)
     * *Quan hệ tô-pô* (`within`, `intersects`, `adjacent_to`)
     * *Tổng hợp & đếm* (Count, Area, Length aggregation)
     * *Suy luận đa nguồn* (Multi-source: kết hợp ràng buộc không gian từ OSM và thuộc tính văn bản từ Wikipedia)
  3. Đánh giá trên 2 thiết lập: tập con chuẩn tiếng Anh từ **GS-QA** và tập dữ liệu tiếng Việt **`VN-SpatialKGQA`** (giai đoạn đầu tập trung **TP. Hồ Chí Minh**, kiến trúc pipeline tổng quát hóa để dễ mở rộng sang các tỉnh/thành khác của Việt Nam).
* **Ngoài phạm vi (Out-of-scope):**
  * Dẫn đường giao thông theo thời gian thực (real-time traffic routing / turn-by-turn navigation).
  * Suy luận không gian 3D (chiều cao tòa nhà, địa hình độ cao) hoặc không gian từ ảnh/video (Visual Spatial QA).
  * Huấn luyện/fine-tuning LLM quy mô lớn từ đầu.

### 1.3. Đầu vào, Đầu ra và Ràng buộc (Input / Output)

* **Input:**
  * Câu hỏi ngôn ngữ tự nhiên $q$ (tiếng Anh hoặc tiếng Việt).
  * Đồ thị tri thức không gian $\mathcal{G}$ (tệp JSON/Graph + hình học GeoJSON/WKT + đoạn ngữ nghĩa Wikipedia liên kết).
* **Output:**
  * Câu trả lời $a$ thuộc 1 trong 5 kiểu: *(i)* Tên thực thể / danh sách thực thể, *(ii)* Tọa độ / vị trí, *(iii)* Giá trị số (khoảng cách km/m, diện tích, độ dài, số lượng), *(iv)* Phương hướng (8 hướng chính / góc phương vị), *(v)* Nhị phân (Có/Không).
  * *(Tùy chọn cho khả năng giải thích)* Truy vết các thực thể và phép toán không gian đã thực thi.
* **Ràng buộc:** Hệ thống phải suy luận có căn cứ từ $\mathcal{G}$ (giảm ảo giác địa lý của LLM), hỗ trợ đa dạng kiểu đầu ra và chịu được biến thể tên địa danh tiếng Việt (có dấu/không dấu, tên tắt).

### 1.4. Ví dụ minh họa (Input → Output)

* **Ví dụ 1 (Khoảng cách & Lân cận — Tiếng Việt):**
  * *Input:* `"Bệnh viện nào nằm gần Chợ Bến Thành nhất và cách bao xa?"`
  * *Spatial KG Reasoning:* Liên kết `Chợ Bến Thành` (Point) → tìm các nút loại `hospital` gần nhất bằng khoảng cách trắc địa (geodesic distance).
  * *Output:* `"Bệnh viện Đa khoa Sài Gòn (~0.18 km)"`
* **Ví dụ 2 (Suy luận đa nguồn OSM + Wikipedia + Phương hướng):**
  * *Input:* `"Trường đại học công lập nào được thành lập trước năm 1980 nằm về phía Đông của Dinh Độc Lập?"`
  * *Spatial KG Reasoning:* Lọc nút `university` có góc phương vị (bearing) thuộc hướng Đông so với `Dinh Độc Lập` (OSM geometry) ∩ kiểm tra thuộc tính `công lập` & `năm thành lập < 1980` (Wikipedia/Wikidata).
  * *Output:* Danh sách thực thể thỏa mãn cả hai ràng buộc không gian và ngữ nghĩa.

---

## 2. Phân tích Các Tài liệu Tham khảo Chính

### 2.1. Tài liệu tham khảo #1 (Trục chính): GS-QA (2026)

* **Thông tin bài báo:** Majid Saeedan, Muhammad Shihab Rashid, Ahmed Eldawy, Vagelis Hristidis (UC Riverside). *"GS-QA: A Benchmark for Geospatial Question Answering"*, arXiv:2605.22811v1 (2026).
* **Mã nguồn chính thức:** https://github.com/MajidSas/GS-QA
* **Dữ liệu & Quy mô:**
  * **2.800 cặp hỏi–đáp** sinh từ **28 template**, xây dựng trên **OpenStreetMap (OSM)** kết hợp **Wikipedia**.
  * Bao phủ đa dạng đối tượng hình học (Point, Line, Polygon), vị từ không gian (khoảng cách, lân cận, giao nhau, hướng, lọc theo hướng *towards*) và nhiều kiểu đầu ra (tên thực thể, tọa độ, khoảng cách, hướng, đếm, diện tích/chiều dài).
  * Mỗi câu hỏi có kèm truy vấn SQL chuẩn đối chiếu và hỗ trợ **multi-source reasoning** (kết hợp hình học OSM + tri thức thực tế Wikipedia).
* **Baseline & Đánh giá trong bài:**
  * Đánh giá 9 hệ thống baseline dựa trên LLM (như GPT-4o, Claude, Ministral) theo 3 nhóm: *Direct Prompting*, *RAG*, và *Text-to-SQL*.
  * Kết hợp độ đo QA văn bản truyền thống với độ đo sai số không gian đặc thù (**distance error**, **angular error**).
* **Phát hiện cốt lõi & Khoảng trống cho LM08:**
  * LLM làm khá ổn các câu tra cứu tên thực thể cơ bản, nhưng **suy giảm mạnh** khi gặp vị từ không gian phức tạp, câu hỏi đa nguồn (multi-source) và câu trả lời dạng số/đo lường không gian.
  * → Đây chính là **động lực khoa học trực tiếp** cho phương pháp đề xuất *Neuro-Symbolic Spatial KGQA* của nhóm LM08.

### 2.2. Tài liệu tham khảo #2 (Nhánh đối chiếu): SPARTQA (NAACL 2021)

* **Thông tin bài báo:** Roshanak Mirzaee, Hossein Rajaby Faghihi, Qiang Ning, Parisa Kordjamshidi. *"SPARTQA: A Textual Question Answering Benchmark for Spatial Reasoning"*, NAACL-HLT 2021 (`2021.naacl-main.364`).
* **Bản chất & Quy mô:**
  * Tập trung vào **suy luận không gian định tính trên văn bản** (dựa trên mô tả cảnh trực quan NLVR), gồm 2 phần: `SpartQA-Auto` (sinh tự động bằng ngữ pháp hình thức & luật suy luận; Train: 23.584 câu hỏi / Dev: 15.092 / Test: 15.216) và `SpartQA-Human` (đánh giá độ khó thực tế).
  * Gồm 4 dạng câu hỏi: `YN` (Yes/No), `FR` (Find Relation), `FB` (Find Block), `CO` (Choose Object), mô hình hóa quan hệ phương hướng tương đối (*left, right, above, below*), khoảng cách định tính (*near, far*) và tô-pô RCC-8.
* **Phát hiện chính:** Các mô hình ngôn ngữ (BERT, ALBERT, XLNet) gặp khó khăn lớn với suy luận không gian đa bước; tiền huấn luyện bổ sung trên `SpartQA-Auto` giúp cải thiện đáng kể năng lực suy luận không gian (chuyển giao tốt sang *bAbI* và *boolQ*).
* **Vai trò trong đồ án LM08:** Dùng trong phần *Related Work* để phân biệt rõ hai nhánh lớn của Spatial QA (*không gian định tính từ văn bản* vs. *không gian địa lý có cấu trúc/hình học trên Spatial KG*).

### 2.3. Các công trình Spatial KGQA kinh điển (Bổ trợ cho tên đề tài LM08)

* **YAGO2geo & WorldKG:** Các đồ thị tri thức địa không gian quy mô lớn mở rộng tri thức ngữ nghĩa bằng hình học chi tiết (Point/Line/Polygon) trích từ OpenStreetMap và nguồn địa chính.
* **GeoQA2 & GeoQuestions1089 (ISWC):** Bộ benchmark gồm **1.089 câu hỏi** ghép cặp với truy vấn **GeoSPARQL** trên YAGO2/YAGO2geo (có cả tập con lỗi chính tả `GeoQuestions_w`). GeoQA2 dịch câu hỏi sang GeoSPARQL bằng NER + template và tối ưu tốc độ bằng tiền tính toán quan hệ tô-pô (*materializing topological relations*).

---

## 3. So sánh Các Hướng Tiếp cận & Phương án Dự phòng

### 3.1. Bảng So sánh 3 Hướng Bài toán (Giữ đầy đủ để đối chiếu & dự phòng chuyển hướng)

| Hướng tiếp cận                                                      | Đại diện tiêu biểu            | Biểu diễn tri thức không gian                                               | Cơ chế suy luận chính                                                      | Ưu điểm                                                                                                 | Hạn chế còn tồn tại                                                              | Vai trò trong LM08                                                                                                                                          |
| :---------------------------------------------------------------------- | :--------------------------------- | :------------------------------------------------------------------------------ | :----------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------ | :----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Hướng 1: Geospatial KGQA *(Đã chốt làm trục chính)*** | GS-QA (2026), WorldKG              | Spatial KG địa lý (OSM + Wikipedia/Wikidata, kèm Point/Line/Polygon)        | LLM + Truy xuất đồ thị / Text-to-Query / Bộ tính toán hình học        | Thực tế cao, hợp thế mạnh Python/API, mở rộng dữ liệu Việt Nam tự nhiên, chạy 100% miễn phí | Chất lượng phụ thuộc độ phủ OSM & khả năng liên kết thực thể            | **Trục chính** cho Seminar & thực nghiệm cuối kỳ                                                                                                 |
| **Hướng 2: Textual Spatial Reasoning**                          | SPARTQA (NAACL 2021)               | Văn bản mô tả cảnh + luật định tính (RCC-8, trái/phải, trên/dưới) | Fine-tuning LM / suy luận logic trên đồ thị quan hệ trích từ văn bản | Kiểm soát tốt suy luận đa bước, đánh giá chuẩn (Accuracy/F1), nhẹ dữ liệu                    | Không có tọa độ/bản đồ thực tế; bản dịch tiếng Việt kém tự nhiên     | **Đối chiếu trong Related Work**; *dự phòng chuyển hướng* nếu muốn chuyển sang suy luận logic thuần NLP không cần dữ liệu bản đồ |
| **Hướng 3: Semantic Web / GeoSPARQL**                           | GeoQA2, YAGO2geo, GeoQuestions1089 | RDF Triple Store + hình học chuẩn GeoSPARQL                                  | Semantic Parsing (NL → GeoSPARQL theo template)                               | Chuẩn hóa ngữ nghĩa KG rất chặt chẽ, truy vấn chính xác                                          | Hạ tầng nặng (GraphDB/Fuseki), template cứng nhắc, phủ dữ liệu Việt Nam yếu | **Đối chiếu trong Related Work**; *dự phòng chuyển hướng* nếu giảng viên yêu cầu bắt buộc dùng chuẩn RDF/GeoSPARQL                  |

### 3.2. Các Phương án Phương pháp trong Hướng 1 (Trạng thái: *Dự kiến — Chưa khóa cứng*)

Sau khi chốt **Hướng 1 (Geospatial KGQA)**, nhóm bảo lưu **3 phương án thiết kế phương pháp đề xuất** (sẽ chọn 1 phương án ưu tiên trình bày trong Seminar và có thể điều chỉnh sau phản hồi giảng viên hoặc sau khi khảo sát sâu repo `MajidSas/GS-QA`):

| Phương án                                                    | Cơ chế cốt lõi                                                                                                                                               | Ưu điểm                                                                                                                   | Hạn chế / Rủi ro                                                                                 | Mức ưu tiên hiện tại                             |
| :-------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------- | :---------------------------------------------------- |
| **A. Neuro-Symbolic Spatial KGQA**                        | LLM phân rã câu hỏi thành kế hoạch JSON → Entity Grounding tiếng Việt → **Hàm hình học Python/Shapely tất định** → Tổng hợp đáp án. | Độ chính xác khoảng cách/góc tuyệt đối, ít tốn lượt gọi API free, dễ giải thích & dễ làm Ablation Study. | Kế hoạch JSON cố định có thể kém linh hoạt với câu hỏi đa bước quá tự do.          | **Ưu tiên #1 (Dự kiến trình bày chính)** |
| **B. Agentic Tool-Calling (ReAct / Function Calling)**    | Trang bị bộ tool không gian (`find_entity`, `distance`, `bearing`, `within`, `wiki_lookup`) để LLM tự quyết định gọi lặp nhiều bước.     | Linh hoạt với câu hỏi multi-hop phức tạp, bắt kịp xu hướng LLM Agent.                                              | Tốn nhiều API call hơn (dễ chạm rate-limit free tier), khó kiểm soát vòng lặp sai.        | **Dự phòng #1 / Mở rộng**                   |
| **C. Hybrid Entity-Linked Text-to-SQL + Self-Correction** | Kế thừa Text-to-SQL của GS-QA, bổ sung bước liên kết thực thể/schema trước khi sinh SQL + tự sửa lỗi khi truy vấn fail/rỗng.                    | So sánh trực diện 1–1 với baseline Text-to-SQL của GS-QA.                                                              | Nhạy cảm với lỗi cú pháp SQL/Spatial SQL, ít nổi bật khía cạnh "Knowledge Graph" hơn A. | **Dự phòng #2**                               |
