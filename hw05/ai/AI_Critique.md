# HW05 — AI Critique

**Trần Quốc Vỹ · 23120410**

AI dựng plan JMeter nhanh và tính số liệu khá chuẩn, nhưng nhiều lần chọn sai điều cần đo. Bản Load đầu đặt `stopthread` khi có lỗi, nên VU sẽ giảm dần và tải thực tế thấp hơn cấu hình. Pilot đầu chạy trên Java 25 thoát mã 0 dù JTL không có mẫu HTTP nào. Ở Stress và Spike, AI chọn trần 24 và 18 VU rồi tắt listener, chưa có số đo chứng minh mức đó tạo áp lực. Khi thăm dò lại, 144 VU với think-time 300–600 ms đạt 304,45 request/giây mà vẫn chưa thấy điểm bão hòa.

Phần phân tích log cho thấy một kiểu thiên lệch khác. AI kết luận Spike hồi phục sau khoảng 6 giây dựa trên p95 gộp. Tách theo label, Search ở cửa sổ đó là 4 ms, vượt ngưỡng 3,6 ms, và mốc xác nhận theo từng label là 35 giây. AI cũng đề xuất rút ngắn transaction Checkout, trong khi route chỉ chạy một lệnh INSERT.

AI bỏ sót vì nó kiểm cú pháp và mã thoát trước khi kiểm dữ liệu sinh ra. Nó suy từ mẫu thiết kế phổ biến thay vì đọc mã SUT, và chỉ thấy JTL mà không thấy RAM của máy dùng chung. Prompt ban đầu cũng chưa nêu tiêu chí hồi phục theo từng label.

Nguyên tắc tôi rút ra là mỗi kết luận phải truy về được raw log, đối chiếu với SQLite và mã nguồn. Tôi cần yêu cầu số đo thăm dò trước khi duyệt tham số, tách số liệu theo label và pha, và ghi rõ giới hạn khi bằng chứng chưa đủ.
