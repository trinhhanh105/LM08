# Bộ Câu hỏi Phản biện Seminar & Câu trả lời Chi tiết — Đề tài LM08

> **Mục đích:** Chuẩn bị cho phần Q&A sau bài trình bày Seminar (19 slides trong `slides/LM08_Seminar_Spatial_KGQA.pptx`).  
> Các câu hỏi được xây dựng bám sát từng yêu cầu trong **Mục II — Yêu cầu cho Seminar (`LM-code_requirements.pdf`)**, đặc biệt xoáy sâu vào những điểm giảng viên thường kiểm tra để đánh giá nhóm có thực sự hiểu bài toán, dữ liệu và thiết kế thực nghiệm hay không.

---

## Nhóm 1 — Giới thiệu, Động lực & Phạm vi Bài toán (Mục II.1 & II.2)

### Câu 1: Tên đề tài là *“Spatial Knowledge Graphs”*, nhưng bài báo chính nhóm chọn (GS-QA 2026) lại dùng Spatial Database (PostGIS/OSM). Nhóm có đang làm lệch đề tài không?
* **Ý đồ giảng viên:** Kiểm tra nhóm có nhận ra khoảng cách giữa tên đề tài (`Spatial KG`) và bài báo khởi đầu (`Spatial DB`), và có khả năng tự định nghĩa bài toán chặt chẽ hay không.
* **Trả lời ngắn (30s):** Không bị lệch ạ. Nhóm định nghĩa tường minh bài toán trên một **Spatial Knowledge Graph** $\mathcal{G}=(\mathcal{V},\mathcal{E},\mathcal{A},\mathcal{M})$ (tương tự mô hình WorldKG/YAGO2geo), trong đó nút mang hình học + thuộc tính ngữ nghĩa Wikidata/Wikipedia và cạnh mã hóa trực tiếp các quan hệ không gian (`within`, `intersects`, `near`). GS-QA được dùng làm tài liệu tham khảo cho bài toán, bộ độ đo hình học và benchmark so sánh chuẩn quốc tế — hoàn toàn phù hợp tinh thần tài liệu `Notes` chỉ là tài liệu khởi đầu.
* **Trả lời chi tiết:**
  1. Trong nghiên cứu hiện đại (như *WorldKG*, *YAGO2geo*), một **Spatial Knowledge Graph** khác KG truyền thống ở chỗ thực thể không chỉ có bộ ba `(subject, predicate, object)` rời rạc mà còn gắn **biểu diễn hình học chuẩn** (`Point`, `LineString`, `Polygon`) và các quan hệ tô-pô/khoảng cách/phương hướng.
  2. Trong `data/vn_spatial_kg/hcmc_spatial_kg.json`, nhóm đã biểu diễn tường minh đồ thị TP.HCM gồm **127 thực thể** (`95` POI, `13` Polygon quận, `19` LineString sông/đường) liên kết với **1.454 cạnh quan hệ không gian** (`within=95`, `intersects=39`, `near=1.320`) cùng thuộc tính ngữ nghĩa từ Wikidata & Wikipedia tiếng Việt.
  3. So với việc dựng triple-store GeoSPARQL cồng kềnh, biểu diễn Spatial KG nhẹ dưới dạng JSON/Graph + bộ toán tử hình học Python vẫn giữ trọn bản chất đồ thị tri thức không gian nhưng dễ kết hợp với LLM, dễ mở rộng dữ liệu Việt Nam và phù hợp tài nguyên miễn phí.

---

### Câu 2: Tại sao nhóm lại đưa bài báo tham khảo thứ hai (SPARTQA, NAACL 2021) vào *Related Work* thay vì làm trục chính?
* **Ý đồ giảng viên:** Xem nhóm có đọc hiểu cả hai bài báo trong cột `Note` và biết so sánh hợp lý không.
* **Trả lời ngắn (30s):** Hai bài báo đại diện cho 2 nhánh rất khác nhau của Spatial QA: **SPARTQA** xử lý suy luận không gian định tính trên văn bản mô tả khối hình tổng hợp (trái/phải, trên/dưới, RCC-8), không có tọa độ hay đồ thị tri thức địa lý thực tế; còn **GS-QA (2026)** mới hơn, thực tế hơn và rất tự nhiên để mở rộng dữ liệu địa lý Việt Nam. Nhóm vẫn bảo lưu SPARTQA để đối chiếu học thuật (và làm phương án dự phòng nếu cần).
* **Trả lời chi tiết:**
  * SPARTQA gồm `SpartQA-Auto` (~53.892 câu hỏi sinh bằng ngữ pháp hình thức trên ảnh cảnh NLVR) và `SpartQA-Human`, tập trung vào tiền huấn luyện mô hình ngôn ngữ (BERT/ALBERT/XLNet) trên GPU.
  * Nếu đi theo SPARTQA: *(i)* việc mở rộng sang tiếng Việt chỉ là dịch câu tổng hợp (“khối vuông đỏ nằm bên trái khối tròn xanh”), ít giá trị thực tiễn; *(ii)* thế mạnh của nhóm là Python/crawl/API và tài nguyên 100% miễn phí không thuận lợi cho fine-tuning LM quy mô lớn.
  * Do đó chọn **Geospatial KGQA** làm trục chính và đặt **SPARTQA** ở nhánh đối chiếu trong *Related Work* là quyết định có cơ sở cả về học thuật lẫn tính khả thi.

---

### Câu 3: Phạm vi bài toán của nhóm loại trừ dẫn đường giao thông (routing) và không gian 3D. Vậy khoảng cách trong đồ án được định nghĩa như thế nào để tránh gây hiểu nhầm cho người dùng?
* **Ý đồ giảng viên:** Kiểm tra tính chặt chẽ và độc lập của phần *Problem Description* (ràng buộc input/output).
* **Trả lời ngắn (30s):** Nhóm định nghĩa rõ khoảng cách là **khoảng cách đường chim bay trắc địa (geodesic / Haversine distance)** trên mặt cầu WGS84 giữa tọa độ 2 thực thể (đơn vị `km`), ghi tường minh ngay trong câu hỏi tiếng Việt (ví dụ *"Khoảng cách đường chim bay từ..."*) và nhất quán với cách `ST_Distance(..., geography)` tính trong GS-QA.
* **Trả lời chi tiết:**
  * Khoảng cách đi đường bộ (*road-network routing*) phụ thuộc đồ thị giao thông một chiều và tình trạng kẹt xe theo thời gian thực — nằm ngoài phạm vi Spatial KGQA tĩnh.
  * Trong `src/data/spatial_geom.py`, nhóm dùng công thức **Haversine** với bán kính trung bình Trái Đất $R = 6371.0088\text{ km}$ và góc phương vị ban đầu (*initial bearing*, $0^\circ$ = Bắc, $90^\circ$ = Đông, $180^\circ$ = Nam, $270^\circ$ = Tây), quy về 8 hướng chính giống hệt `get_angle_desc()` trong `baselines/evaluate.py` của GS-QA.

---

## Nhóm 2 — Dữ liệu & Chất lượng Dữ liệu (Mục II.4)

### Câu 4: GS-QA gốc có 2.800 câu nhưng không có sẵn chia `train/dev/test`. Nhóm sẽ trích tập con và chia `dev/test` như thế nào để tránh rò rỉ dữ liệu (*data leakage*) khi tinh chỉnh prompt?
* **Ý đồ giảng viên:** Kiểm tra tính chặt chẽ về mặt phương pháp thực nghiệm (điểm hiện đang hơi khái quát ở Slide 9).
* **Trả lời ngắn (30s):** Đúng là GS-QA gốc không chia sẵn train/dev/test vì thiết kế cho đánh giá zero/few-shot. Nhóm sẽ lấy **tập con phân tầng 10 câu/template × 28 templates = 280 câu** (dùng seed cố định `42`), sau đó chia **20% `dev` (56 câu — 2 câu/template)** chỉ dùng để tinh chỉnh prompt/schema JSON, và **80% `test` (224 câu — 8 câu/template)** giữ kín hoàn toàn cho đánh giá cuối cùng.
* **Trả lời chi tiết:**
  * Với các hệ thống dựa trên LLM prompting/RAG/Neuro-Symbolic, ta không huấn luyện trọng số mô hình nên không cần tập `train` lớn, nhưng **vẫn bắt buộc có tập `dev` tách biệt** để chọn few-shot examples và tinh chỉnh prompt/quy tắc entity grounding mà không "overfit" lên tập `test`.
  * Tương tự với **`VN-SpatialKGQA v1.1`** (`232` câu trên 16 nhóm vị từ), nhóm đã chia phân tầng sẵn `dev = 57 câu (25%)` (`vn_hcmc_qa_v1_dev.json`) và `test = 175 câu (75%)` (`vn_hcmc_qa_v1_test.json`) bằng seed cố định. Mọi tuning prompt và lỗi phát hiện khi phát triển chỉ nhìn trên `dev`.

---

### Câu 5: Hãy mô tả cụ thể cấu trúc một nút (node) và một cạnh (edge) trong Spatial KG TP.HCM mà nhóm đã xây dựng?
* **Ý đồ giảng viên:** Kiểm tra xem nhóm có thực sự xây dữ liệu dạng Spatial KG hay chỉ lưu bảng phẳng (điểm Slide 10 chưa in snippet JSON).
* **Trả lời ngắn (30s):** Trong `data/vn_spatial_kg/hcmc_spatial_kg.json`, đồ thị gồm 3 loại nút đa hình học (`pois` dạng `Point`, `regions` dạng `MultiPolygon`, `lines` dạng `MultiLineString`) và mảng `edges` chứa 3 loại cạnh tường minh (`within`, `intersects`, `near`). Mỗi nút đều chứa `id`, `name`, `aliases` (gồm cả tiếng Anh & không dấu), `geometry`, `wikidata_id` và `semantic_attributes`.
* **Trả lời chi tiết (Ví dụ thật trích từ `hcmc_spatial_kg.json`):**
  ```json
  {
    "id": "poi:dinh_doc_lap",
    "entity_type": "poi",
    "name": "Dinh Độc Lập",
    "aliases": ["Dinh Độc Lập", "Dinh Doc Lap", "Hội trường Thống Nhất"],
    "category": "landmark",
    "wikidata_id": "Q933384",
    "geometry": { "type": "Point", "lat": 10.777017, "lon": 106.695403, "wkt": "POINT (106.695403 10.777017)" },
    "semantic_attributes": {
      "inception_year": 1955,
      "wikipedia_vi_title": "Dinh Độc Lập",
      "wikipedia_summary_vi": "Dinh Độc Lập là một tòa dinh thự tại Thành phố Hồ Chí Minh..."
    }
  }
  ```
  Cạnh mẫu trong `edges`:
  * `{"source": "poi:dinh_doc_lap", "target": "region:quan_1", "relation": "within"}`
  * `{"source": "waterway:song_sai_gon", "target": "region:quan_1", "relation": "intersects"}`
  * `{"source": "poi:dinh_doc_lap", "target": "poi:cho_ben_thanh", "relation": "near", "distance_km": 0.571, "bearing_deg": 150.1, "direction_vi": "Đông Nam"}`

---

### Câu 6: Tập `VN-SpatialKGQA` mới chỉ có 95 POI và 13 quận ở TP.HCM — như vậy có quá nhỏ hoặc thiếu tính tổng quát không? Làm sao đảm bảo câu hỏi không bị máy móc hoặc sai đáp án?
* **Ý đồ giảng viên:** Thách thức về quy mô, tính đại diện và chất lượng dữ liệu tự xây.
* **Trả lời ngắn (30s):** Quy mô 127 thực thể đa hình học (1.454 cạnh) và 232 cặp QA được chọn có chủ đích để **cân bằng giữa độ sạch tuyệt đối (100% kiểm duyệt được bởi nhóm 2 người)** và **đủ 16 nhóm vị từ khó** tương đương GS-QA, đồng thời chạy lặp lại được Ablation Study trên API miễn phí. Về tính tổng quát, nhóm đánh giá song song trên cả **tập con GS-QA (tiếng Anh, toàn nước Mỹ)** lẫn **`VN-SpatialKGQA` (tiếng Việt, TP.HCM)**, và crawler được tham số hóa qua `REGION_CONFIGS` để dễ mở rộng sang Hà Nội/tỉnh khác.
* **Trả lời chi tiết:**
  1. **Kiểm soát sai số đáp án (Ground Truth):** Nhóm đã tự kiểm toán toàn bộ 112 POI ban đầu, loại 11 mục nhiễu/đóng cửa (`Roller Coaster`, `Saigon Water Park`, `Hanoi International American Hospital`...), sửa tọa độ `Đại học RMIT Việt Nam` bị Wikidata gắn nhầm sang Quận 8 về đúng Quận 7, lọc đồng bộ `within = 95/95` trong 13 quận, và dùng `viewbox + bounded=1` lấy đủ 19/19 tuyến trung tâm Quận 1.
  2. **Kiểm duyệt câu hỏi tự nhiên:** Ở đầu Giai đoạn 2, cả 2 thành viên sẽ rà soát chéo tập `test` (175 câu) và diễn đạt lại (*paraphrase*) một phần câu hỏi sang ngôn ngữ tự nhiên đa dạng hơn để tránh mô hình chỉ khớp cứng mẫu câu template.
  3. **Ghi nhận hạn chế minh bạch (Open-world vs. Closed-KG):** Nhóm nêu rõ trong phát biểu bài toán rằng các câu hỏi như `within+count` hay `range+count` được đánh giá theo **đồ thị tri thức đóng $\mathcal{G}$** đã cung cấp, đúng chuẩn đánh giá KGQA/GS-QA.

---

### Câu 7: Nhóm tính diện tích polygon (Quận) và giao cắt đường–quận bằng Python thuần mà không dùng PostGIS/Shapely — liệu có bị sai số lớn không?
* **Ý đồ giảng viên:** Kiểm tra hiểu biết toán học/GIS đằng sau `spatial_geom.py`.
* **Trả lời ngắn (30s):** Sai số cực nhỏ (< 0.5%) và nhóm đã **đối chứng trực tiếp với diện tích hành chính thực tế của TP.HCM**. Vì phạm vi là cấp đô thị (~15 km × 15 km quanh vĩ độ $10.78^\circ\text{N}$), phép chiếu phẳng địa phương hiệu chỉnh theo $\cos(\bar{\phi})$ kết hợp công thức Shoelace cho diện tích khớp đến 2 chữ số thập phân: Quận 1 = `7.75 km²` (thực tế `7.72 km²`), Quận 4 = `4.18 km²` (thực tế `4.18 km²`), Quận 7 = `35.79 km²` (thực tế `35.69 km²`).
* **Trả lời chi tiết:**
  * Khoảng cách điểm–điểm và chiều dài polyline dùng công thức **Haversine cầu** ($R = 6371.0088\text{ km}$).
  * `within` dùng thuật toán **Ray-Casting Point-in-Polygon** chuẩn; `intersects` kiểm tra đồng thời đỉnh nằm trong đa giác và giao điểm đoạn thẳng (*segment-segment orientation test*).
  * Trong Giai đoạn 2, nhóm có thể đối chiếu chéo thêm với `shapely` + `pyproj` (định chuẩn UTM Zone 48N cho TP.HCM) để khẳng định độ lệch gần như bằng 0.

---

## Nhóm 3 — Phương pháp Đề xuất & Baselines (Mục II.5)

### Câu 8: Cụ thể ở Bước 1 (*LLM JSON Decomposer*) của phương pháp Neuro-Symbolic, LLM sẽ sinh ra JSON như thế nào? Hãy cho ví dụ với 2 câu khó nhất của GS-QA là `T7` (multi-source) và `T10` (`towards`)!
* **Ý đồ giảng viên:** Kiểm tra xem kiến trúc trên Slide 13 có thực sự khả thi chi tiết hay chỉ vẽ hộp cho đẹp (điểm Slide 13 chưa minh họa mẫu JSON).
* **Trả lời ngắn (30s):** Thay vì viết câu PostGIS SQL dài dễ sai tên cột/hàm, LLM chỉ chọn 1 toán tử trong danh sách hữu hạn (`knn`, `range`, `within`, `intersects`, `direction`, `towards`, `area`, `length`, `angle`) và điền các trường JSON đơn giản. Ví dụ với `T7` (`OSM → Wiki`), JSON có thêm trường `semantic_attribute: "inception_year"`; với `T10` (`towards`), JSON chỉ định `anchor`, `destination` và `target_category`.
* **Trả lời chi tiết (2 ví dụ JSON kế hoạch cụ thể):**
  * **Ví dụ 1 — Câu đa nguồn kiểu `T7` (*“Bảo tàng gần Nhà thờ Đức Bà Sài Gòn nhất được thành lập năm nào?”*):**
    ```json
    {
      "spatial_op": "knn",
      "anchor": "Nhà thờ Đức Bà Sài Gòn",
      "target_category": "museum",
      "k": 1,
      "semantic_lookup": { "required": true, "attribute": "inception_year" },
      "output_type": "multi_source_attribute"
    }
    ```
    → Bước 2 liên kết `"Nhà thờ Đức Bà Sài Gòn"` → `poi:nha_tho_duc_ba`; Bước 3a chạy `knn` tìm `poi:bao_tang_chung_tich_chien_tranh` (`0.751 km`); Bước 3b tra `semantic_attributes.inception_year` (và fallback sang trích xuất từ `wikipedia_summary_vi` nếu `P571` bị `null`!) → trả về **`1975`**.
  * **Ví dụ 2 — Câu lọc hướng kiểu `T10` (*“Khi di chuyển từ Landmark 81 hướng về Bảo tàng TP.HCM, bệnh viện nào gần điểm xuất phát nhất?”*):**
    ```json
    {
      "spatial_op": "knn_towards",
      "anchor": "Landmark 81",
      "destination": "Bảo tàng Thành phố Hồ Chí Minh",
      "target_category": "hospital",
      "half_angle_deg": 45,
      "output_type": "name"
    }
    ```
    → Bước 3a gọi `is_towards(anchor, destination, cand, half_angle_deg=45.0)` trên toàn bộ nút `hospital` rồi lấy `min(distance)` → **`Bệnh viện Nhi đồng 2`**.

---

### Câu 9: Câu hỏi `T8` (`multi_source2`) trong GS-QA đi theo chiều ngược lại (*Wikipedia → OSM*, ví dụ *"attraction gần công viên có sức chứa 10.000 khán giả ở Phoenix"*). Kiến trúc Neuro-Symbolic của nhóm xử lý `T8` thế nào?
* **Ý đồ giảng viên:** Kiểm tra sâu kiến trúc có xử lý được câu hỏi đa nguồn 2 chiều không (điểm rất sắc!).
* **Trả lời ngắn (30s):** Kiến trúc 4 bước hỗ trợ cả 2 chiều đa nguồn bằng cờ `resolve_anchor_via_semantic`: với `T7` (*OSM → Wiki*), hệ thống tìm thực thể bằng Spatial Engine (3a) trước rồi tra ngữ nghĩa (3b); còn với `T8` (*Wiki → OSM*), hệ thống dùng Bước 3b (tìm kiếm trên thuộc tính/tóm tắt Wikipedia hoặc LLM + RAG) để giải mã thực thể neo (`"the park that can hold 10000 spectators"` → `Maryvale Baseball Park`) rồi mới truyền nút neo đó vào Spatial Engine (3a) để chạy `knn`!
* **Trả lời chi tiết:**
  * JSON kế hoạch cho `T8` bổ sung trường `anchor_semantic_query`:
    ```json
    {
      "anchor_semantic_query": "park that can hold 10000 spectators in Phoenix, AZ",
      "spatial_op": "knn",
      "target_category": "attraction",
      "output_type": "name"
    }
    ```
  * Trong báo cáo cuối kỳ, nhóm sẽ báo cáo tách riêng hiệu năng của nhóm `T7` (Spatial → Semantic) và `T8` (Semantic → Spatial) để phân tích rõ chiều suy luận nào khó hơn.

---

### Câu 10: Nhóm làm sao so sánh công bằng giữa Baseline `Text-to-Query` và phương pháp đề xuất trên tập con GS-QA mà không cần cài PostgreSQL/PostGIS nặng cho toàn nước Mỹ?
* **Ý đồ giảng viên:** Kiểm tra tính khả thi thực tế của Giai đoạn 2 trên máy cá nhân / tài nguyên miễn phí.
* **Trả lời ngắn (30s):** Có 2 cách hoàn toàn khả thi và minh bạch: *(1)* Trên **`VN-SpatialKGQA v1.1`** (TP.HCM), cả 4 phương pháp (Direct, RAG, Text-to-SQL trên SQLite/DuckDB Spatial, và Neuro-Symbolic) đều chạy trực tiếp từ đầu trên cùng một Spatial KG TP.HCM và cùng 2 backbone LLM miễn phí; *(2)* Trên **tập con GS-QA (tiếng Anh)**, nhóm xây dựng tiểu đồ thị / bảng SQLite cục bộ từ chính `question_entities` + `answers` + ngữ cảnh lân cận (hoặc đối chiếu trực tiếp với `baseline_answers.json` chính thức của 9 baseline đã có sẵn trong repo `MajidSas/GS-QA`!).
* **Trả lời chi tiết:**
  * Điểm thuận lợi lớn là trong repo `MajidSas/GS-QA`, mỗi thư mục `benchmark/T{i}/{j}/` đều chứa sẵn file **`baseline_answers.json`** của cả 9 baseline gốc (GPT-4o, Sonnet 4.6, Ministral-14B × Direct/RAG/Text2SQL). Nhờ đó nhóm vừa có số liệu đối chiếu chuẩn 100% từ bài báo gốc, vừa có thể tự chạy đối chứng hoàn toàn công bằng 4 phương pháp trên tập `VN-SpatialKGQA` tiếng Việt và tập con GS-QA.

---

### Câu 11: Nếu câu hỏi tiếng Việt dùng tên tắt (*"BV Chợ Rẫy"*, *"ĐH KHTN"*) hoặc viết không dấu (*"cho ben thanh"*), Bước 2 (*Entity Grounding*) xử lý thế nào?
* **Ý đồ giảng viên:** Kiểm tra kỹ thuật NLP cụ thể cho tiếng Việt (vượt khỏi mức khẩu hiệu).
* **Trả lời ngắn (30s):** Bước 2 áp dụng pipeline 3 tầng nhẹ hoàn toàn bằng Python: *(1)* Chuẩn hóa từ viết tắt địa danh Việt Nam (`BV` → `Bệnh viện`, `ĐH` → `Đại học`, `CV` → `Công viên`, `TP.HCM / Sài Gòn` → `Thành phố Hồ Chí Minh`) và tách dấu Unicode (`strip_accents`); *(2)* Khớp chính xác trên bảng `aliases` song ngữ đã dựng sẵn trong KG; *(3)* Nếu chưa khớp tuyệt đối, dùng so khớp mờ (token Jaccard + `difflib` / Levenshtein) hoặc cosine similarity của multilingual embedding nhẹ (`paraphrase-multilingual-MiniLM-L12-v2` trên CPU/Colab Free) để chọn top-k thực thể ứng viên.
* **Trả lời chi tiết:** Trong phần *Ablation Study*, nhóm sẽ tắt riêng module chuẩn hóa tiếng Việt này để đo trực tiếp mức sụt giảm F1 trên tập `VN-SpatialKGQA` (và trên tập kiểm thử không dấu/tên tắt).

---

## Nhóm 4 — Đánh giá, Phân tích Kết quả & Đạo đức Trích dẫn (Mục II.6, II.7, II.8, II.9)

### Câu 12: Với độ đo Relative Error $\frac{|y - \hat{y}|}{y}$, nếu đáp án đúng $y = 0$ (ví dụ câu `count` có 0 bệnh viện) hoặc mô hình dự đoán ra một số cực lớn (outlier), công thức bị chia cho 0 hoặc làm hỏng trung bình thì sao?
* **Ý đồ giảng viên:** Kiểm tra độ chín chắn khi thiết kế độ đo đánh giá (một bẫy toán học rất hay gặp!).
* **Trả lời ngắn (30s):** Rất chính xác ạ! Nhóm xử lý triệt để cả 2 biên này: *(i)* Trong tập đánh giá, các câu `count/distance/area/length` đều được kiểm tra $y > 0$ (và nếu $y = 0$ thì đánh giá bằng Exact Match riêng); *(ii)* Nhóm **kẹp (cap) Relative Error tối đa ở `1.0`** (tức sai lệch ≥ 100% tính là 1.0, giống chuẩn xử lý outlier trong đánh giá số học) và báo cáo song song **Accuracy@5% / Accuracy@10%** để bảng kết quả không bị 1 câu outlier kéo lệch trung bình.
* **Trả lời chi tiết:** Đồng thời, nhóm tách rõ tỷ lệ **Attempted Rate** (tỷ lệ câu hệ thống trả về đáp án hợp lệ, không bị lỗi cú pháp/rỗng) giống file `attempted_rates.csv` của GS-QA, để không xảy ra chuyện một hệ thống từ chối trả lời các câu khó nhằm "làm đẹp" điểm trung bình.

---

### Câu 13: Khi dùng *LLM-as-a-Judge* (Slide 15), làm sao nhóm tránh được thiên vị *self-preference bias* và đảm bảo kết quả đánh giá đáng tin cậy?
* **Ý đồ giảng viên:** Kiểm tra tính nghiêm túc khi nhắc đến `LLM-as-a-judge` (bắt buộc mô tả rõ tiêu chí & quy trình theo PDF).
* **Trả lời ngắn (30s):** Thứ nhất, nhóm **chỉ dùng LLM-as-a-Judge làm kênh bổ trợ** cho câu trả lời văn bản mở (còn kết quả chính vẫn dùng 100% độ đo tự động tất định EM/F1/MAPE/Angular Error). Thứ hai, để tránh *self-preference bias*, nhóm chọn **model Judge khác họ với model sinh câu trả lời** (ví dụ chấm chéo: dùng Gemini làm judge cho Llama/Qwen và ngược lại), chạy ở `temperature = 0` với rubric 3 mức (0/1/2) cố định. Thứ ba, 2 thành viên sẽ **chấm thủ công mù (blind)** 50 mẫu ngẫu nhiên rồi tính **Cohen's Kappa ($\kappa$)** để chứng minh độ đồng thuận cao với judge.

---

### Câu 14: Nhóm nói sẽ làm *Ablation Study* và *Error Analysis*. Dự kiến lỗi lớn nhất của phương pháp đề xuất *Neuro-Symbolic Spatial KGQA* sẽ nằm ở đâu?
* **Ý đồ giảng viên:** Kiểm tra tư duy phản biện — nhóm có thấy trước giới hạn của chính phương pháp mình đề xuất không?
* **Trả lời ngắn (30s):** Nhóm dự đoán 2 điểm nghẽn lớn nhất của Neuro-Symbolic sẽ là: *(1)* **Lỗi phân rã ở Bước 1 (Planning Error)** — ví dụ LLM nhầm giữa `range` và `knn` hoặc hiểu sai câu tiếng Việt dài có nhiều mệnh đề điều kiện; và *(2)* **Lỗi lan truyền chuỗi (Cascading Error)** — nếu Bước 2 liên kết sai thực thể neo (ví dụ nhầm cơ sở 1 và cơ sở 2 của một trường đại học) thì dù Bước 3 tính hình học chính xác 100% vẫn ra đáp án sai.
* **Trả lời chi tiết:** Chính vì thấy trước rủi ro *Cascading Error* này, nhóm thiết kế thêm **Bước 4 (Self-Verifier & Fallback)** để kiểm tra nếu kết quả trung gian rỗng hoặc lệch kiểu đầu ra sẽ kích hoạt truy xuất lại thực thể ứng viên thứ 2 hoặc hỏi lại LLM tinh chỉnh kế hoạch JSON (và đo tác động của Bước 4 trong Ablation Study).

---

### Câu 15: Liệu giới hạn 4 trang ACL Short Paper ở Giai đoạn 2 có đủ chỗ để trình bày cả 2 bộ dữ liệu, 4 phương pháp, Ablation và Error Analysis không?
* **Ý đồ giảng viên:** Kiểm tra năng lực quản trị dự án và tính thực tế của kế hoạch giai đoạn 2.
* **Trả lời ngắn (30s):** Hoàn toàn đủ nếu giữ kỷ luật ngân sách trang từ đầu (nhóm đã phân bổ sẵn trong `docs/00_project_plan.md`): ưu tiên **~1.0 trang cho Results & Analysis** và **~0.8 trang cho Method**, viết cô đọng *Related Work* (~0.3 trang), dồn chi tiết prompt templates, danh sách đầy đủ 16 templates tiếng Việt, bảng kết quả chi tiết từng template và ví dụ định tính mở rộng sang **Appendix** (không tính vào giới hạn 4 trang theo đúng quy định PDF).

---

### Câu 16: Hai thành viên phân công công việc như thế nào để bảo đảm công bằng và không bị phụ thuộc nhau khi chạy Giai đoạn 2?
* **Ý đồ giảng viên:** Kiểm tra tổ chức nhóm 2 thành viên.
* **Trả lời ngắn (30s):** Nhóm chia theo mô hình **Primary Owner – Cross-Reviewer**:
  * **Vai A (Dữ liệu, Spatial KG & Đánh giá):** Hoàn thiện `VN-SpatialKGQA` + tập con GS-QA, cài đặt toàn bộ module độ đo trong `src/eval/`, vẽ biểu đồ, viết chính *Problem Description* & *Experimental Setup*, đóng gói Google Drive (Mục 9).
  * **Vai B (Mô hình, Thực nghiệm & Phân tích):** Cài đặt 3 Baseline + Neuro-Symbolic trong `src/models/`, chạy thực nghiệm & Ablation có cache JSONL, thực hiện *Error Analysis*, viết chính *Related Work*, *Method*, *Results & Analysis* & *Mục 8*.
  * Cả 2 cùng chốt phạm vi, kiểm duyệt chéo chất lượng dữ liệu tiếng Việt, chấm 50 mẫu thủ công và rà soát toàn bộ báo cáo ACL 4 trang.
