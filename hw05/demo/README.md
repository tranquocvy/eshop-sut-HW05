# Quay demo HW05

1. Đọc [Video 1 — Task 1](Video1_Task1_Runbook.md), tick checklist rồi quay ba lượt live theo thứ tự Load → Stress → Spike. Kết thúc bằng bằng chứng Endurance T05.
2. Đọc [Video 2 — Agent Skill](Video2_Skill_Runbook.md). Quay phần thiết kế skill, giao việc cho agent bằng một prompt, agent chạy smoke mới và báo kết quả.
3. Xem lại hai bản dựng, đăng unlisted rồi điền hai ô link trong [README bài nộp](../README.md) và [Report](../Report.md).

Mở PowerShell 7 từ root repo. Các lệnh một dòng gọi [demo.py](demo.py). Script tạo Node/SQLite độc lập và lưu log, JTL, HTML cùng bản JMX chỉ để xem listener trong `../.runtime/demo`. Mỗi lần `prepare` tạo một thư mục mới. Các kết quả T04/T05/T07 đã nộp được mở hoặc đọc lại từ repo.
