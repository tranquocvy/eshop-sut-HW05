**Khoa Công nghệ Thông tin (FIT) – Trường Đại học Khoa học Tự nhiên (HCMUS)**

**CHÍNH SÁCH AI · BIỂU MẪU — 2026 v1.0**

# Biểu mẫu Khai báo Sử dụng AI

*Khai báo theo các hoạt động thực tế từ T00 đến T08.*

## 1. Thông tin Môn học & Sinh viên

| Mục | Giá trị |
| --- | --- |
| Môn học | Kiểm chứng Phần mềm |
| Mã bài tập | HW05-AI |
| Tên bài tập | Performance Testing |
| Chính sách AI | Open, theo đề HW05-AI |
| Cấp độ AI (1–5) | 4 |
| Ngày lập khai báo | 18/11/2026 |
| Họ tên sinh viên | Trần Quốc Vỹ |
| MSSV | 23120410 |

## 2. Câu hỏi Khai báo

### 1. Công cụ AI đã dùng

OpenAI Codex.

### 2. Giai đoạn nào của bài tập có dùng AI

- [x] Đọc và đối chiếu đề.
- [x] Lập khung và soạn tài liệu, báo cáo, hồ sơ AI.
- [x] Thiết lập repository và working tree.
- [x] Thiết kế, viết và chạy test plan.
- [x] Phân tích dữ liệu kiểm thử và đề xuất tối ưu.
- [x] Đề xuất Continuous Performance Testing và đóng gói Agent Skill.
- [x] Dựng nháp AI Critique và hoàn thiện bộ nộp.

### 3. Prompt / nhiệm vụ chính cho AI

- [P-000](PromptLog.md#p-000) lưu yêu cầu đọc và hiểu đề.
- [P-001](PromptLog.md#p-001) lưu yêu cầu thực hiện HW05 và quy trình review T00–T08.
- [P-002](PromptLog.md#p-002) lưu câu trả lời xác nhận đích GitHub và nguồn SUT.
- [P-003](PromptLog.md#p-003) lưu yêu cầu xác định workflow và chạy smoke môi trường (T01).
- [P-006](PromptLog.md#p-006) và [P-008](PromptLog.md#p-008) lưu yêu cầu và review Load plan (T02).
- [P-011](PromptLog.md#p-011) và [P-012](PromptLog.md#p-012) lưu yêu cầu và review Stress, Spike (T03).
- [P-014](PromptLog.md#p-014) đến [P-041](PromptLog.md#p-041) lưu các lượt đo và review T04.
- [P-042](PromptLog.md#p-042) đến [P-047](PromptLog.md#p-047) lưu thiết kế, thực thi và duyệt Endurance (T05).
- [P-049](PromptLog.md#p-049) lưu phân tích JTL ở chat riêng, [P-053](PromptLog.md#p-053) lưu review phần đối chiếu (T06).
- [P-055](PromptLog.md#p-055) lưu đề xuất Continuous Performance Testing, [P-057](PromptLog.md#p-057) lưu yêu cầu Agent Skill (T07).

### 4. Phần cụ thể AI đóng góp

Codex đọc đề, thiết lập repo, soạn cấu trúc tài liệu, thiết kế và sửa bốn plan JMeter, tạo CSV và script provision, chạy các lượt đo, tính lại số liệu JTL, phân tích log, đề xuất tối ưu và pipeline, đóng gói Agent Skill. [Đánh giá từng sản phẩm](AI_Audit_Report.md)

### 5. Cách tôi rà soát, chỉnh sửa hoặc xác minh đầu ra AI

Tôi xác nhận repository công khai `tranquocvy/eshop-sut-HW05` và nguồn SUT `ttbhanh/eshop-sut` qua [P-002](PromptLog.md#p-002). Mỗi bước được review trước khi commit, các yêu cầu sửa và kết quả nằm ở cột 5 của [AI Audit Report](AI_Audit_Report.md). Số liệu được tính lại từ JTL và đối chiếu SQLite. Tôi chụp ảnh giám sát, quay và thuyết minh hai video.

### 6. Trích dẫn

[1] OpenAI, “Codex,” nội dung trao đổi từ 18/11/2026. [Prompt Log](PromptLog.md)

## 3. Cam đoan Trung thực

*Bằng việc ký tên dưới đây, tôi cam đoan thông tin khai báo ở trên là chính xác và đầy đủ. Tôi hiểu rằng việc không khai báo hoặc khai báo sai lệch về việc dùng AI sẽ bị coi là vi phạm liêm chính học thuật và có thể dẫn đến điểm 0 cho bài tập cùng việc bị chuyển lên hội đồng kỷ luật.*

| Mục | Giá trị |
| --- | --- |
| Họ tên sinh viên | TRẦN QUỐC VỸ |
| MSSV | 23120410 |
| Lớp / Khóa | 23_3 |
| Ngày ký | 02/12/2026 |
| Chữ ký | Trần Quốc Vỹ |

## Tham khảo

Med Kharbach, *AI Use Policy Templates for Higher Education*, 2026, CC BY-NC-SA 4.0. Biểu mẫu được FIT@HCMUS điều chỉnh cho môn Kiểm chứng Phần mềm.
