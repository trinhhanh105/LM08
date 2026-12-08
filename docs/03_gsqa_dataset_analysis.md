# Phân tích Chi tiết Bộ dữ liệu & Baseline Thực nghiệm của GS-QA (`MajidSas/GS-QA`)

> **Nguồn kiểm chứng trực tiếp:** Repo chính thức `https://github.com/MajidSas/GS-QA` (đã clone cục bộ vào `data/gsqa/repo`).  
> **Lưu ý kỹ thuật trên Windows:** Repo có một số file mẫu `generator/templates/*:*.txt` chứa ký tự `:` (không hợp lệ với tên file Windows), nhưng toàn bộ commit đã tải thành công trong `data/gsqa/repo/.git` và có thể truy xuất sạch toàn bộ 2.800 câu hỏi, mã nguồn baseline và bảng kết quả bằng lệnh `git show` hoặc trích xuất qua Python.

---

## 1. Cấu trúc Benchmark & Schema Dữ liệu

* **Quy mô:** **2.800 câu hỏi** chia đều cho **28 template** (`T1`–`T28`, mỗi template đúng 100 câu hỏi).
* **Nguồn dữ liệu gốc:** Dữ liệu **OpenStreetMap (OSM) khu vực Hoa Kỳ** (tách thành 5 bảng PostGIS: `pois`, `regions`, `roads`, `parks`, `lakes`) kết hợp **Wikipedia / Wikidata** cho câu hỏi đa nguồn (*multi-source*).
* **Cấu trúc 1 file `question.json`:**
  * `id`, `type` (tên template gồm vị từ + kiểu đầu ra, ví dụ `knn+name+multi_source1`), `answer_type` (`name`, `loc`, `angle`, `count`, `distance`, `area`, `length`).
  * `question`: Câu hỏi ngôn ngữ tự nhiên (tiếng Anh).
  * `sql`: Truy vấn PostGIS SQL chuẩn đối chiếu.
  * `answers`: Mảng đối tượng kết quả kèm đầy đủ thuộc tính OSM (`osm_id`, `geometry` dạng WKT, `poi_name`, `wikidata`, địa chỉ...) và trường đáp án chuyên biệt (`distance`, `angle`, `count`, `multi_source_answer`, `multi_source_attribute`...).
  * `question_entities`: Thực thể neo (*anchor entities*) kèm `geo_wkt`, giúp dễ dàng lập trình bộ đánh giá hoặc dựng tiểu đồ thị không gian.

---

## 2. Danh sách đầy đủ 28 Template (`T1` – `T28`) & Ví dụ thực tế

| Nhóm đầu ra | Template ID | `type` | Ví dụ câu hỏi thực tế trong GS-QA |
| :--- | :---: | :--- | :--- |
| **Entity Name (12 templates)** | `T1` | `range+name` | *Do you know of a museum not farther than 150 km from Children's Hospital Colorado...?* |
| | `T2` | `range:non_spat_filter+name` | *Could you find me a fusion restaurant located within 190 km of Rose Art Museum...?* |
| | `T3` | `range:direction+name` | *Which park are situated within 80 km following the southwest direction from DoubleTree...?* |
| | `T4` | `range:towards+name` | *Which stadium are present within 100 km as I go toward Paul Lange Arboretum from SpringHill Suites...?* |
| | `T5` | `knn+name` | *What's the closest fast food restaurant in the vicinity of Schoolhouse Gallery...?* |
| | `T6` | `knn:non_spat_filter+name` | *What's the closest local museum near where Action Behavior Centers... is?* |
| | **`T7`** | **`knn+name+multi_source1`** | *When was the nearest museum from Hickory Grove Riverfront, Cary, IL established?* *(OSM + Wiki)* |
| | **`T8`** | **`knn+name+multi_source2`** | *What's the nearest attraction relative to the park that can hold 10000 spectators in Phoenix, AZ?* *(Wiki + OSM)* |
| | `T9` | `knn:direction+name` | *What is the closest attraction east of House of Air, San Francisco, CA?* |
| | `T10` | `knn:towards+name` | *Which café is closest while moving toward National Electronics Museum from Battle of the Bulge Memorial?* |
| | `T11` | `intersects:area_max+name` | *What's the largest recorded common in Pennsylvania?* |
| | `T12` | `intersects:length_max+name` | *Which cycle way is the longest one in Arapahoe County, Colorado?* |
| **Location (8 templates)** | `T13`–`T16` | `range[:filter/dir/towards]+loc` | *Where can I locate a museum inside a 120 km travel distance from Legoland Discovery Center...?* |
| | `T17`–`T20` | `knn[:filter/dir/towards]+loc` | *Where's the nearest hotel that lies northeast of Cox Science Center and Aquarium...?* |
| **Direction / Angle (2)** | `T21`–`T22` | `range+angle`, `knn+angle` | *What's the direction of travel to reach the nearest university from Adventure Sports in Hershey?* |
| **Count (2)** | `T23`–`T24` | `range+count`, `intersects+count` | *What's the total number of universities in Levy County, Florida?* |
| **Distance (2)** | `T25`–`T26` | `range+distance`, `knn+distance` | *How far away is the nearest golf course with respect to Golden Gate Bridge Lookout?* |
| **Area & Length (2)** | `T27`–`T28` | `intersects:area_total+area`, `intersects:length_total+length` | *What's the overall area covered by parks in Ohio?* / *Total length of all footways in NYC?* |

---

## 3. Bộ Độ đo Đánh giá Chính thức (Trích từ `baselines/evaluate.py`)

GS-QA đánh giá hai tầng (*full-text* và *parsed*) bằng các công thức chuyên biệt theo kiểu đầu ra:
1. **Entity Name (`name`):** Token-level **Precision, Recall, F1** (sau khi lowercase, bỏ dấu câu và English stopwords).
2. **Location (`loc`):** Kết hợp P/R/F1 địa chỉ + **Geodesic Distance Error** (`pyproj.Geod.inv` sau bước geocode).
3. **Direction (`angle`):** Phân loại 8 hướng chính (`north`, `northeast`, ..., `northwest`) tính P/R/F1 + **Normalized Angular Error**:
   $$\text{AngularError}(\hat{\theta}, \theta) = \frac{\min(|\hat{\theta} - \theta|,\; 360^\circ - |\hat{\theta} - \theta|)}{180^\circ} \in [0, 1] \quad (\text{càng thấp càng tốt})$$
4. **Numeric Measurements (`count`, `distance`, `area`, `length`):** **Relative Error**:
   $$\text{RelErr}(\hat{y}, y) = \frac{|y - \hat{y}|}{y} \quad (\text{càng thấp càng tốt})$$

---

## 4. Số liệu Thực nghiệm Gốc của GS-QA (9 Baselines + Shuffled)

*(Trích chính xác từ `baselines/exp_tables/parsed_eval_by_output_type.csv` — dùng trực tiếp cho Slide 7 & Slide 9, ghi rõ nguồn GS-QA 2026)*

### 4.1. Kết quả tổng hợp theo kiểu đầu ra (Parsed Evaluation)

| Kiểu đầu ra (Độ đo) | Shuffled | Ministral-14B Direct | GPT-4o Direct | Sonnet-4.6 Direct | GPT-4o RAG | Sonnet-4.6 RAG | Ministral-14B Text2SQL | GPT-4o Text2SQL | Sonnet-4.6 Text2SQL |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`name`** (F1 ↑) | 0.166 | 0.197 | 0.225 | 0.231 | 0.204 | 0.211 | 0.261 | 0.429 | **0.649** |
| **`loc`** (F1 ↑) | 0.180 | 0.236 | 0.227 | 0.280 | 0.257 | 0.226 | 0.240 | 0.294 | **0.418** |
| **`angle`** (F1 ↑ / Err ↓) | 0.370 / 0.322 | 0.327 / 0.369 | 0.395 / 0.318 | 0.421 / 0.309 | 0.425 / 0.325 | 0.344 / 0.402 | 0.429 / 0.329 | 0.677 / 0.177 | **0.793 / 0.134** |
| **`distance`** (RelErr ↓) | 1.000 | 0.937 | 0.884 | 0.922 | 0.782 | 0.523 | 0.757 | 0.693 | **0.164** |
| **`count`** (RelErr ↓) | 0.973 | 0.850 | 0.817 | 0.795 | 0.900 | 0.884 | 0.707 | 0.660 | **0.521** |
| **`area`** (RelErr ↓) | 0.964 | 0.967 | 0.981 | 0.977 | 0.845 | 0.680 | 0.894 | 0.779 | **0.509** |
| **`length`** (RelErr ↓) | 0.999 | 0.934 | 0.901 | 0.928 | 0.949 | 0.927 | 0.684 | 0.809 | **0.467** |

### 4.2. Điểm yếu chí mạng ở các câu hỏi khó (Trích từ `name_parsed_scores.csv`)
Ngay cả mô hình mạnh nhất (**Sonnet 4.6 + Text2SQL**) vẫn sụp đổ mạnh ở các bài toán khó:
* **`T7` (`knn+name+multi_source1` — OSM → Wikipedia):** Sonnet-4.6 Text2SQL F1 = **0.153**, GPT-4o Text2SQL = **0.089**, Ministral-14B Text2SQL = **0.027**, Direct/RAG ≈ **0.03–0.05**.
* **`T10` (`knn:towards+name` — lọc hướng di chuyển *towards*):** Sonnet-4.6 Text2SQL F1 = **0.272**, GPT-4o Text2SQL = **0.158**, Ministral-14B Text2SQL = **0.092**.
* **`T4` (`range:towards+name`):** Sonnet-4.6 Text2SQL F1 = **0.451**, GPT-4o Text2SQL = **0.407**.

### 4.3. Phân tích lỗi SQL của Text-to-SQL (Trích từ `sql_error_summary.csv` trên 2.800 truy vấn)

| Mô hình LLM | SQL hợp lệ (`valid`) | `column_does_not_exist` | `function_does_not_exist` | `missing_from` | `syntax_error` | `timeout` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Ministral-3 14B** | **1.409 / 2.800 (50.3%)** | **728** | **227** | 174 | 54 | 46 |
| **GPT-4o** | **2.221 / 2.800 (79.3%)** | **155** | **277** | 1 | 20 | 29 |
| **Sonnet 4.6** | **2.473 / 2.800 (88.3%)** | 94 | 94 | 3 | 0 | 50 |

---

## 5. Kết luận Chiến lược Rút ra cho Đồ án LM08

1. **Bằng chứng thực nghiệm cực mạnh cho Seminar (Slide 2, 7, 13–14):**
   * *Direct LLM* và *Text-RAG* gần như thất bại toàn diện với các phép đo không gian (sai số tương đối `distance/area/length` lên tới **80–98%**, F1 `name` chỉ **0.20–0.23**).
   * *Text-to-SQL* tốt hơn hẳn nhưng **cực kỳ dễ vỡ với mô hình nhỏ/miễn phí**: trên Ministral-14B, gần **50% truy vấn SQL bị lỗi không chạy được** chủ yếu vì ảo giác tên cột (`728` lỗi) và ảo giác hàm PostGIS (`227` lỗi); ngay cả GPT-4o cũng có tới **277 lỗi ảo giác hàm PostGIS**.
2. **Định vị trực tiếp Phương pháp đề xuất của LM08 (Neuro-Symbolic Spatial KGQA):**
   * Thay vì ép LLM viết raw PostGIS SQL phức tạp, phương pháp của LM08 chỉ yêu cầu LLM xuất **kế hoạch JSON có cấu trúc gọn nhẹ** (chọn từ danh sách toán tử không gian hữu hạn), kết hợp **Entity Grounding** và **thực thi hình học tất định bằng Python/Shapely** + **truy vấn Wikipedia có cấu trúc cho multi-source (`T7`, `T8`)**.
   * Điều này đánh thẳng vào 2 lỗ hổng lớn nhất của GS-QA: *(i)* tỷ lệ lỗi cú pháp/ảo giác hàm của LLM nhỏ trên Text-to-SQL và *(ii)* hiệu năng cực thấp ở câu hỏi đa nguồn (`T7`: F1 chỉ 0.03–0.15) và vị từ *towards* (`T10`: F1 chỉ 0.09–0.27).
3. **Cách lấy tập con GS-QA cho Giai đoạn 2 (100% miễn phí):**
   * Vì mỗi template `T1`–`T28` đã có sẵn đầy đủ 100 câu trong `data/gsqa/repo/.git`, nhóm có thể trích xuất nhanh một **tập con phân tầng (ví dụ 8–10 câu / template = 224–280 câu)** đại diện đầy đủ cả 28 template để chạy so sánh trên API miễn phí mà không cần cài PostgreSQL/PostGIS nặng cho toàn bộ nước Mỹ.
