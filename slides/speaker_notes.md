# Kịch bản Thuyết trình Seminar — Đề tài LM08 (19 Slides)

> **Thời lượng gợi ý:** 12–15 phút (khoảng 35–50 giây/slide) + 5 phút Q&A.
> **Phân vai gợi ý:** Thành viên A (Slide 1–5, 9–11, 17–19) • Thành viên B (Slide 6–8, 12–16).

## Slide 1: Trang tiêu đề — LM08
- **Người trình bày gợi ý:** Thành viên A
- **Ghi chú nói:** Giới thiệu tên đề tài LM08, 2 thành viên và 4 điểm nhấn chính của seminar: chốt trục Geospatial KGQA, 2 tài liệu tham khảo chính, đóng góp dữ liệu TP.HCM và thiết kế chạy trên 100% tài nguyên miễn phí.

## Slide 2: Bối cảnh: Vì sao LLM gặp khó khăn với Câu hỏi Không gian?
- **Người trình bày gợi ý:** Thành viên A
- **Ghi chú nói:** Nhấn mạnh 3 con số thực tế từ GS-QA (2026): hỏi trực tiếp LLM sai số khoảng cách/diện tích lên tới 88-98%, Text-to-SQL lỗi gần 50% trên model 14B, và F1 câu hỏi đa nguồn chỉ 0.15. Do đó cần gắn LLM với Spatial Knowledge Graph và bộ tính hình học.

## Slide 3: Các Ứng dụng Thực tế của Spatial KGQA
- **Người trình bày gợi ý:** Thành viên A
- **Ghi chú nói:** Trình bày 4 nhóm ứng dụng đời thực giúp người nghe thấy rõ giá trị thực tiễn của bài toán, đặc biệt khi gắn với dữ liệu đô thị Việt Nam như TP. Hồ Chí Minh.

## Slide 4: Phát biểu Bài toán, Phạm vi & Đặc tả Input / Output
- **Người trình bày gợi ý:** Thành viên A
- **Ghi chú nói:** Slide này trình bày bài toán hoàn toàn độc lập với phương pháp giải quyết: định nghĩa hình thức Spatial KG G=(V, E, A, M), ranh giới trong/ngoài phạm vi và đặc tả rõ Input/Output gồm 5 kiểu đầu ra.

## Slide 5: Minh họa Trực quan: Từ Bản đồ TP.HCM đến Spatial KG & Input/Output
- **Người trình bày gợi ý:** Thành viên A
- **Ghi chú nói:** Giới thiệu trực tiếp bản đồ Spatial KG thật nhóm đã xây dựng cho TP.HCM (13 quận, 19 tuyến sông/đường, 95 POI) và phóng to trung tâm Quận 1 với 2 ví dụ Input→Output cụ thể: một câu phương hướng + bán kính và một câu đa nguồn kết hợp năm thành lập.

## Slide 6: Bức tranh 3 Hướng Tiếp cận Chính trong Spatial QA
- **Người trình bày gợi ý:** Thành viên B
- **Ghi chú nói:** Giải thích rõ 3 nhánh nghiên cứu lớn trong Spatial QA. Nhấn mạnh nhóm chốt Hướng 1 (Geospatial KGQA) làm trục chính, đồng thời bảo lưu Hướng 2 (SPARTQA) và Hướng 3 (GeoSPARQL) để đối chiếu học thuật và dự phòng chuyển hướng sau Seminar nếu cần.

## Slide 7: Phân tích Thực chứng: GS-QA (2026) vs. SPARTQA (NAACL 2021)
- **Người trình bày gợi ý:** Thành viên B
- **Ghi chú nói:** Đưa ra bằng chứng định lượng thật trích trực tiếp từ mã nguồn MajidSas/GS-QA: Direct & RAG chỉ đạt F1~0.20; Text-to-SQL lỗi tới 49.7% trên Ministral-14B (728 lỗi cột + 227 lỗi hàm PostGIS) và sụp đổ ở T7 đa nguồn (0.15) và T10 towards (0.27).

## Slide 8: So sánh Các Hướng Tiếp cận & Khoảng trống Nghiên cứu cho LM08
- **Người trình bày gợi ý:** Thành viên B
- **Ghi chú nói:** Tóm tắt bằng bảng so sánh cô đọng và chốt lại 3 khoảng trống nghiên cứu cụ thể mà đồ án LM08 sẽ giải quyết: lỗi ảo giác SQL ở LLM nhỏ, suy luận đa nguồn yếu (T7) và thiếu benchmark Spatial KGQA tiếng Việt.

## Slide 9: Bộ Dữ liệu Chuẩn Tham chiếu: GS-QA (arXiv 2026)
- **Người trình bày gợi ý:** Thành viên A
- **Ghi chú nói:** Trình bày đầy đủ thông tin bộ dữ liệu GS-QA đã kiểm chứng trực tiếp từ repo MajidSas/GS-QA: nguồn, quy mô 2.800 câu/28 templates, cấu trúc JSON, và kế hoạch trích xuất tập con phân tầng (224–280 câu) để đánh giá chuẩn trên tài nguyên miễn phí.

## Slide 10: Đóng góp Điểm cộng: Tập VN-SpatialKGQA v1.1 (TP. Hồ Chí Minh)
- **Người trình bày gợi ý:** Thành viên A
- **Ghi chú nói:** Trình bày tập dữ liệu VN-SpatialKGQA v1.1 nhóm đã xây dựng thật cho TP. Hồ Chí Minh (triển khai trước TP.HCM, kiến trúc mô-đun theo REGION_CONFIGS để mở rộng sang Hà Nội và các tỉnh thành khác sau). Nhấn mạnh đầy đủ 3 kiểu hình học và 16 nhóm vị từ.

## Slide 11: Thách thức Chất lượng Dữ liệu & Quy trình Làm sạch Thực tế (TP.HCM)
- **Người trình bày gợi ý:** Thành viên A
- **Ghi chú nói:** Đây là slide ghi điểm sâu về tư duy dữ liệu: trình bày 4 lỗi thực tế nhóm đã tự phát hiện và xử lý minh bạch trong code (cleaning_rules) thay vì nói lý thuyết chung chung — đặc biệt lỗi tọa độ RMIT lệch Quận 8 và đường trùng tên ngoại thành.

## Slide 12: Hệ thống 3 Baseline Tham chiếu (Kế thừa Thiết lập GS-QA)
- **Người trình bày gợi ý:** Thành viên B
- **Ghi chú nói:** Trình bày rõ 3 baseline chuẩn sẽ được nhóm cài đặt để so sánh công bằng với phương pháp đề xuất, chạy trên 2 backbone LLM miễn phí và có cơ chế lưu cache JSONL từng câu.

## Slide 13: Phương pháp Đề xuất Dự kiến: Neuro-Symbolic Spatial KGQA
- **Người trình bày gợi ý:** Thành viên B
- **Ghi chú nói:** Trình bày luồng 4 bước của kiến trúc Neuro-Symbolic Spatial KGQA (ưu tiên #1, có thể tinh chỉnh sau góp ý Seminar). Nhấn mạnh ý tưởng cốt lõi: LLM chỉ làm việc giỏi nhất là hiểu ngôn ngữ & sinh kế hoạch JSON ngắn gọn; toàn bộ toán học hình học giao cho Python tất định.

## Slide 14: Điểm Khác biệt so với Tham khảo & Các Phương án Thiết kế Cân nhắc
- **Người trình bày gợi ý:** Thành viên B
- **Ghi chú nói:** Cho thấy nhóm đã phân tích kỹ các phương án thiết kế trong Hướng 1 (A: Neuro-Symbolic Planner, B: Agentic Tool-Calling, C: Hybrid Self-Correcting SQL) và giải thích rõ vì sao chọn A làm ưu tiên #1 trên hạ tầng free tier.

## Slide 15: Ma trận Thực nghiệm & Bộ Độ đo Đánh giá Tự động
- **Người trình bày gợi ý:** Thành viên B
- **Ghi chú nói:** Trả lời rõ 4 câu hỏi yêu cầu của Seminar Mục 6: dùng độ đo nào, phản ánh khía cạnh gì, tại sao chọn, và so sánh những mô hình nào. Bổ sung tiêu chí LLM-as-a-judge / kiểm chứng thủ công.

## Slide 16: Kế hoạch Phân tích Định lượng (Ablation) & Định tính (Error Analysis)
- **Người trình bày gợi ý:** Thành viên B
- **Ghi chú nói:** Khẳng định nhóm không chỉ nộp bảng điểm số mà sẽ mổ xẻ nguyên nhân định lượng (phân rã theo 6 vị từ + Ablation Study 3 thành phần) và định tính (phân loại 4 nhóm lỗi trên 50–100 ca sai kèm ví dụ cụ thể).

## Slide 17: Hướng Phát triển Dự kiến & Lộ trình Hoàn thiện Giai đoạn 2
- **Người trình bày gợi ý:** Thành viên A
- **Ghi chú nói:** Nêu 4 hướng mở rộng xuất phát trực tiếp từ những vấn đề quan sát được trong khảo sát và quá trình xây dựng dữ liệu TP.HCM, kèm lộ trình 4 bước gọn gàng từ sau Seminar đến nộp ACL Short Paper 4 trang.

## Slide 18: Tài liệu Tham khảo Học thuật (Academic References)
- **Người trình bày gợi ý:** Thành viên A
- **Ghi chú nói:** Liệt kê đầy đủ, chuẩn trích dẫn học thuật các công trình chính được khảo sát và đối chiếu trong Seminar.

## Slide 19: Nguồn Dữ liệu, Mã nguồn mở & Ghi nhận Trích dẫn
- **Người trình bày gợi ý:** Thành viên A & B
- **Ghi chú nói:** Ghi rõ nguồn mã nguồn, dữ liệu mở và hình ảnh/số liệu đã dùng trong Seminar, sau đó mời thầy/cô và các bạn đặt câu hỏi góp ý cho phạm vi và phương pháp dự kiến của nhóm.
