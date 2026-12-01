# HW05 — Báo cáo Performance Testing trên EShop

**Trần Quốc Vỹ · 23120410 · 23_3**

## 1. Phạm vi và mốc mã nguồn

HW05-AI kiểm thử hiệu năng REST API của EShop. Bản làm việc lấy từ commit [`85af3ba875c88283615e22cb108f13e2fccaf0e9`](https://github.com/ttbhanh/eshop-sut/tree/85af3ba875c88283615e22cb108f13e2fccaf0e9) trên nhánh `main` của `ttbhanh/eshop-sut`. Tài liệu SUT gồm [đặc tả API](https://github.com/tranquocvy/eshop-sut-HW05/blob/main/api_specification.md) và [hướng dẫn cài đặt](https://github.com/tranquocvy/eshop-sut-HW05/blob/main/setup_guide.md).

Load, Stress, Spike và Endurance dùng cùng workflow trên JMeter. Luồng gồm login, danh sách hoặc tìm kiếm, chi tiết sản phẩm, thêm giỏ và checkout. [Bảng endpoint, cấu hình máy và kết quả smoke](Environment.md)

Repository công khai chứa test plan, dữ liệu và kết quả là [tranquocvy/eshop-sut-HW05](https://github.com/tranquocvy/eshop-sut-HW05).

| Endpoint group | Request trong workflow | Cách workflow bao phủ |
| --- | --- | --- |
| Auth-heavy | `POST /api/login` | Mỗi vòng đăng nhập lại bằng một tài khoản mới, đọc và cập nhật bộ đếm FR-02 trong SQLite rồi ký JWT. |
| Read-heavy | `GET /api/products?search=…`, `GET /api/products/:id` | Tìm theo từ khóa CSV bằng truy vấn `LIKE`, rồi đọc chi tiết theo ID lấy từ kết quả tìm kiếm. |
| Transactional | `POST /api/cart`, `POST /api/checkout` | Gửi JWT của bước login, ghi giỏ trong RAM rồi ghi đơn vào SQLite. Đơn được đối chiếu theo `orderId`. |

## 2. Thiết kế và thực thi

| Hạng mục | Yêu cầu dùng để đối chiếu |
| --- | --- |
| Test plan | Ba plan dùng dữ liệu CSV và có lý giải think-time, ramp-up, số thread hoặc VU. Tên theo `{StudentID}_{ScenarioType}_{YYYYMMDD}`. |
| Báo cáo kết quả | Mỗi kịch bản dùng một report view riêng. Lưu raw log `.jtl` và thư mục HTML report tương ứng. |
| Bằng chứng chạy | Mỗi lượt có ảnh công cụ test cùng mức sử dụng tài nguyên của tiến trình backend. Báo cáo phần cứng gồm ảnh công cụ hệ thống và bảng cấu hình, với hostname khớp các HW trước. |
| Account lockout | Ghi nhận nếu Stress hoặc Spike kích hoạt khóa. Đối chiếu với FR-02 và dùng quy trình reset đã kiểm chứng tại T01. |
| Endurance | Duy trì tải 10–15 phút và báo cáo ngưỡng có số liệu đo. |
| Demo và issue | Demo unlisted từ 6 phút, có công cụ và resource monitor cùng khung hình, với lời thuyết minh tiếng Việt của sinh viên. Issue thực tế có ảnh bằng chứng. |

### Tham số và lý do chọn

| Kịch bản | VU và ramp-up | Think-time | Lý do |
| --- | --- | --- | --- |
| Load | 6 VU, ramp-up 30 s, tổng 150 s | 1–2 s | Mức nền cho máy dùng chung JMeter và backend. Ramp-up cách khoảng 5 s mỗi VU để đăng nhập không dồn cùng lúc. [Load](Load_Plan.md) |
| Stress | 24 → 48 → 96 → 144 VU, mỗi bậc 30 s, ramp-up 2 s | 300–600 ms | Bậc lấy từ lượt thăm dò. Think-time ngắn tăng tải mà không cần thêm thread và RAM. [Stress](Stress_Spike_Plans.md) |
| Spike | 6 VU nền, thêm 138 VU trong 1 s tại giây 60, giữ 20 s | 300–600 ms | Đỉnh gấp 24 lần nền, giữ nguyên think-time để chỉ thay đổi số VU, chừa 70 s quan sát hồi phục. [Spike](Stress_Spike_Plans.md) |
| Endurance | 32 VU, ramp-up 20 s, giữ 900 s | 1–2 s | Thấp hơn trần 144 VU để dành RAM cho giỏ và đơn tích lũy trong 15 phút. [Endurance](T05_Endurance.md) |

### Hướng dẫn AI từng bước

| Bước | Nội dung giao cho AI | Prompt |
| --- | --- | --- |
| 1 | Đọc đặc tả, lập bảng endpoint, kiểm FR-02 và smoke | [P-003](ai/PromptLog.md#p-003) |
| 2 | Chọn tham số Load, thiết kế CSV, assertion, correlation, rồi pilot | [P-006](ai/PromptLog.md#p-006), [P-008](ai/PromptLog.md#p-008), [P-009](ai/PromptLog.md#p-009) |
| 3 | Thiết kế Stress, Spike, quy trình reset, thăm dò và chọn lại mức tải | [P-011](ai/PromptLog.md#p-011), [P-012](ai/PromptLog.md#p-012) |
| 4 | Chạy lần lượt ba kịch bản và đối chiếu JTL với SQLite | [P-019](ai/PromptLog.md#p-019), [P-027](ai/PromptLog.md#p-027), [P-033](ai/PromptLog.md#p-033) |
| 5 | Thiết kế, pilot và chạy Endurance | [P-042](ai/PromptLog.md#p-042), [P-043](ai/PromptLog.md#p-043) |
| 6 | Phân tích JTL ở chat riêng, tái tính và phản biện | [P-049](ai/PromptLog.md#p-049), [P-053](ai/PromptLog.md#p-053) |

### Lỗi và thiếu sót của AI trong test plan

| Bản AI đầu | Vì sao AI sai hoặc sót | Bản sửa |
| --- | --- | --- |
| Thread Group dùng `stopthread` khi sample lỗi. | Giới hạn của model. AI chưa tính hệ quả là số VU thực tế giảm dần khi có lỗi. | Start Next Thread Loop, pilot 09 xác nhận VU chạy tiếp sau lỗi. [P-008](ai/PromptLog.md#p-008) |
| Đọc CSV bằng Groovy tự viết. | Prompt yêu cầu gán dòng CSV theo VU nhưng chưa nêu phải dùng CSV Data Set Config. | Ba CSV Data Set Config chuẩn. [P-008](ai/PromptLog.md#p-008) |
| Mỗi VU giữ một tài khoản suốt lượt. | Chất lượng prompt. [P-006](ai/PromptLog.md#p-006) yêu cầu mỗi VU một tài khoản riêng, chưa tính lockout và giỏ tích lũy qua các vòng. | Một tài khoản cho mỗi vòng, không quay vòng, dừng khi EOF. [P-009](ai/PromptLog.md#p-009) |
| Chọn Java 25 theo `jmeter -v`. Pilot thoát mã 0 nhưng JTL có 0 mẫu. | Giới hạn của model. AI kiểm mã thoát và phiên bản, chưa kiểm khả năng biên dịch Groovy lúc chạy. | Temurin 17, kiểm số mẫu trong JTL. [Pilot](Load_Plan.md) |
| Stress trần 24 VU và Spike 3 → 18 VU, think-time 1–2 s. | AI ngoại suy từ tham số Load khi prompt chưa bắt buộc đo thăm dò. Ở 24 VU chỉ đạt khoảng 16 req/s. | Thăm dò tới 144 VU, chọn bậc theo số đo. [P-012](ai/PromptLog.md#p-012) |
| Tắt Aggregate Report và Response Time Graph. | AI tối ưu bộ nhớ khi chạy CLI và bỏ qua yêu cầu ba report view của đề. | Bật listener, JTL bỏ body và header. [P-012](ai/PromptLog.md#p-012) |
| Bộ 1.250 tài khoản không đủ cho Stress và Spike. | Đặc điểm endpoint. Login khóa theo tài khoản nên nhu cầu dòng tăng theo VU và think-time, AI chưa tính lại sau khi đổi tải. | Tính 6.984 và 2.868 dòng, mở rộng lên 7.500. [P-012](ai/PromptLog.md#p-012) |

### Thiết kế và kiểm chứng từng bước

T01 kiểm chứng năm endpoint trên bản sao backend `85af3ba` tại `http://127.0.0.1:3000`. Cả năm request chính và lượt tìm kiếm `Galaxy` đều trả HTTP 200. Đối chiếu code FR-02 với đặc tả cho thấy sai lệch về số lần đăng nhập sai và thời hạn khóa, đã tái hiện bằng runtime ngày 02/12/2026 (mục 2, Bug report). Smoke kiểm tra trạng thái khóa đặt sẵn, đăng nhập sau khi hết hạn và hai cách reset. [Môi trường và workflow](Environment.md) · [Bằng chứng smoke T01](evidence/t01-smoke.json)

T02 tạo Load plan trên JMeter 5.6.3 và Temurin 17, với mức khởi đầu 6 VU, ramp-up 30 giây, tổng 150 giây và think-time 1–2 giây. Plan đọc ba CSV bằng CSV Data Set Config và cấp một tài khoản mới cho mỗi vòng. Credentials mặc định lấy từ repo sau khi đăng ký tài khoản thử. Sau lỗi sample, VU chạy vòng mới. Khi hết dòng credentials, VU dừng theo cấu hình EOF.

Pilot 05 dùng 3 VU với 1.250 tài khoản đã đăng ký. Có 44 sample đạt, 9 ID đăng nhập riêng biệt và 8 đơn khớp SQLite. Pilot 08 xác minh đường dẫn CSV mặc định từ thư mục làm việc ngoài repo, với 47 sample đạt và 8 đơn khớp SQLite. Pilot 09 xác nhận VU dùng tài khoản kế tiếp sau lỗi assertion và dừng khi hết dòng. Các lượt này xác minh plan và fixture trước khi đo chính. [Thiết kế Load và cách tính số tài khoản](Load_Plan.md) · [Bằng chứng pilot](evidence/t02-pilot.json)

T03 dùng think-time 300–600 ms để tăng mật độ request trong giới hạn RAM của máy chạy chung JMeter và backend. Stress tăng 24 → 48 → 96 → 144 VU với Aggregate Report. Spike đi từ 6 lên 144 rồi về 6 VU với Response Time Graph. Pilot của bản sửa ghi 752/752 sample đạt cho Stress và 502/502 cho Spike. Các lượt nhỏ xác nhận đúng lịch tải và checkout khớp SQLite. [Thiết kế Stress và Spike](Stress_Spike_Plans.md) · [Bằng chứng T03](evidence/t03-pilots.json)

Ở lượt thăm dò 300–600 ms, từ 96 lên 144 VU, p95 checkout tăng từ 21 lên 100 ms và throughput tăng từ 210 lên 304,45 request/giây. Lượt thăm dò chưa xác lập điểm bão hòa. Mốc 144 VU là trần thử nghiệm chọn theo RAM khả dụng của máy dùng chung. Số đo ngắn chưa đủ để kết luận backend chịu được mức tải đó. [JTL thăm dò](evidence/t03-calibration-fast.jtl) · [CPU và RAM](evidence/t03-calibration-fast.csv)

### Kết quả thực thi T04

Ngày 19/11/2026, ba plan được chạy lần lượt trên `GOYOONJUNG` bằng JMeter 5.6.3 CLI non-GUI và Temurin 17, heap tối đa 384 MiB. Mỗi lượt dùng một bản backend mới từ `85af3ba` và SQLite sạch. Các tài khoản được đăng ký lại từ CSV và đối chiếu trong SQLite trước khi đo. [Quy trình reset và bằng chứng](T04_Execution.md)

| Kịch bản | VU thực tế | Request | RPS toàn lượt | p95 (ms) | Lỗi | Checkout khớp đơn |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Load | 6 | 548 | 3,70 | 9 | 0% | 107 |
| Stress | 24 → 48 → 96 → 144 | 20.203 | 170,12 | 10 | 0% | 3.986 |
| Spike | 6 → 144 → 6 | 7.755 | 52,06 | 17 | 0% | 1.490 |

Load chỉ dùng 6 VU với think-time 1–2 giây. Stress và Spike dùng think-time 300–600 ms và trần 144 VU trên máy dùng chung. Stress đạt 316,86 RPS trong các cửa sổ ổn định ở 144 VU, chưa xác lập điểm bão hòa. Spike đạt 314,36 RPS ở đỉnh. Cửa sổ đầu tiên đạt tiêu chí hồi phục kết thúc 35 giây sau khi nhóm Burst dừng. [Số liệu theo bậc, pha và label](T04_Execution.md)

Dashboard mỗi lượt được sinh từ JTL tương ứng. Số mẫu, RPS, p95 và tỷ lệ lỗi được tính lại và đối chiếu theo label. SQLite khớp từng checkout của ba lượt trong bộ nộp. Load chạy lại một lần và Stress chạy lại hai lần để bổ sung ảnh. Lịch sử và ảnh trong báo cáo ghi đúng lượt. CSV CPU/RAM là nguồn số đo tài nguyên dùng cho phân tích. [JTL, dashboard và ảnh giám sát](T04_Execution.md)

Cả ba lượt kết thúc đúng lịch với 0 lỗi, nên không có performance issue từ T04. T04 dùng credentials hợp lệ và không kích hoạt khóa tài khoản FR-02. [Kết quả đối chiếu và giới hạn](T04_Execution.md)

### Report view

Mỗi plan dùng một listener riêng. Ba ảnh dưới đây kết xuất từ chính listener lưu trong plan, nạp JTL đã nộp bằng JMeter 5.6.3.

![Load, Summary Report](evidence/t04/ReportView_Load_SummaryReport.png)

![Stress, Aggregate Report](evidence/t04/ReportView_Stress_AggregateReport.png)

![Spike, Response Time Graph với khoảng gộp 5 giây](evidence/t04/ReportView_Spike_ResponseTimeGraph.png)

### Cấu hình phần cứng và ảnh giám sát

| Hạng mục | Giá trị |
| --- | --- |
| Hostname | `GOYOONJUNG` |
| Máy | Dell G15 5520 |
| CPU | Intel Core i7-12700H, 14 lõi, 20 bộ xử lý logic |
| RAM | 16 GB (15,69 GiB theo Windows) |
| Hệ điều hành | Windows 11 Home 64-bit, build 26300 |

![dxdiag trên máy đo](evidence/t04/hardware_dxdiag_20261130_102029Z.png)

Ảnh terminal JMeter cùng Task Manager theo PID của Node, mỗi scenario một mốc. [Đủ bộ ảnh và mốc giờ](T04_Execution.md)

![Load ở 6 VU](evidence/t04/Load_peak_20261119_011355.png)

![Stress ở 144 VU](evidence/t04/Stress_144VU_20261119_015725.png)

![Spike ở đỉnh 144 VU](evidence/t04/Spike_peak_20261119_013949.png)

### Bug report

Tái hiện FR-02 trên backend `85af3ba` mới khởi động với SQLite sạch. Mỗi lần nhập sai tăng `login_attempts` thêm 2. Sau lần sai thứ hai, mật khẩu đúng trả 403. Ở giây 36 và 179 vẫn trả 403, đến giây 183 trả 200. Đặc tả yêu cầu tăng 1, khóa từ lần sai thứ ba và khóa 30 giây. Sai lệch này ảnh hưởng thiết kế tải, vì mọi fixture nhập sai hai lần sẽ bị loại khỏi lượt đo trong 180 giây. Plan cấp một tài khoản cho mỗi vòng để tránh trạng thái đó. [GitHub Issue 1](https://github.com/tranquocvy/eshop-sut-HW05/issues/1) · [Ảnh trang Issue](evidence/issue/GitHub_Issue_1.png) · [Bug report](evidence/issue/FR02_Issue.md) · [Dữ liệu](evidence/issue/fr02-repro.json) · [Script](evidence/issue/fr02_repro.py)

![Terminal tái hiện FR-02](evidence/issue/fr02_repro_terminal.png)

### Kết quả Endurance T05

Ngày 19/11/2026, Endurance chạy trên máy `GOYOONJUNG` với **32 VU**, ramp-up 20 giây, think-time 1–2 giây và pha giữ tải 15 phút. Hai pilot đầu dừng theo ngưỡng RAM khả dụng. Sau khi tôi giải phóng RAM, pilot thứ ba hoàn tất 110 giây. Lượt chính dùng backend mới với SQLite sạch và 7.500 tài khoản thử đăng ký lại. [Quy trình và lịch sử pilot](T05_Endurance.md)

Mức RPS bền vững quan sát được là **21,26 req/s ở 32 VU trong 15 phút**. Cửa sổ 3 phút cao nhất đạt 21,32 req/s. Toàn lượt gồm ramp-up có **19.333 request, 0 lỗi**, khớp dashboard và 3.858 đơn trong SQLite. `PRAGMA quick_check` trả `ok`. Working set Node cao nhất **64,21 MiB**. Độ dốc working set là **+0,02 MiB/phút trong 12 phút cuối**, thấp hơn ngưỡng 2 MiB/phút. Độ dốc toàn 15 phút là +0,18 MiB/phút để tham khảo. RAM khả dụng thấp nhất là 4.013 MiB. [JTL](results/23120410_Endurance_20261119.jtl) · [Dashboard](results/23120410_Endurance_20261119/index.html) · [CSV CPU/RAM](results/23120410_Endurance_20261119_resources.csv)

| Label | p95 3 phút đầu sau ramp-up (ms) | p95 3 phút cuối (ms) |
| --- | ---: | ---: |
| 01 Login | 3 | 3 |
| 02 Search products | 3 | 2 |
| 03 Product detail | 3 | 2 |
| 04 Add to cart | 2 | 1 |
| 05 Checkout | 11 | 10 |

p95 theo từng label nằm trong ngưỡng ở cả năm cửa sổ. Kết quả giới hạn ở pha đo **15 phút** và cấu hình đã thử trên cùng máy cho Node và JMeter. Giỏ hàng nằm trong RAM của backend và đơn tích lũy vào SQLite. Không ngoại suy công suất tối đa hay kết quả chạy dài hơn. [Cửa sổ đo, tiêu chí và ba ảnh giám sát](T05_Endurance.md)

## 3. Phân tích kết quả và phản biện AI

T06 dùng OpenAI Codex trong chat riêng để phân tích JTL gốc của Stress và Spike. Lịch sử công cụ ghi nhận hai JTL là dữ liệu SUT được đọc trong lượt đó. Tính lại số request, p95, RPS và tỷ lệ lỗi từ JTL chưa phát hiện số liệu sai theo quy ước AI công bố. [Prompt và phản hồi chat riêng](ai/PromptLog.md#p-049) · [Output nguyên văn](ai/T06_External_AI_Raw.txt) · [Script tái tính](evidence/t06/recompute_jtl.py)

Phản biện làm rõ bốn điểm khi diễn giải:

1. Mốc hồi phục Spike khoảng 6 giây dùng p95 gộp. Search ở cửa sổ đầu đạt 4 ms, cao hơn ngưỡng riêng 3,6 ms. T04 xác nhận theo từng label ở 35 giây.
2. Mục tiêu ≥300 req/s ở 144 VU là ngưỡng tạm thời cho think-time 300–600 ms. Thăm dò ở cùng số VU với think-time 1–2 giây đạt 95,18 req/s.
3. Đề xuất 168 hoặc 192 VU vượt trần thử nghiệm của máy dùng chung. RAM khả dụng từng xuống 1.805 MiB ở cửa sổ 144 VU của T03.
4. RPS Search trong Stress là 34,28 theo khoảng toàn lượt và 34,47 theo khoảng riêng của label. Cả hai hợp lệ với mẫu số tương ứng.

Đối chiếu mã nguồn phân loại **1 đề xuất hallucinated** là rút ngắn khối transaction Checkout ở tầng ứng dụng, vì route chỉ gọi một INSERT và dùng transaction ngầm của SQLite. **3 đề xuất feasible có điều kiện** gồm thử WAL, kiểm tra kế hoạch truy vấn Search/Detail và profiling event loop trước khi cân nhắc chuyển tác vụ. Các ngưỡng AI đề xuất cho tải ngắn được đối chiếu với T04 và mức soak riêng của T05. [Báo cáo Task 2](AI_Log_Analysis.md)

## 4. Kết luận và Continuous Performance Testing

Kết quả local mô tả từng profile đã chạy. Stress chưa xác lập điểm bão hòa ở trần 144 VU. Endurance duy trì 21,26 req/s ở 32 VU trong 15 phút. Các mức này phụ thuộc cấu hình tải và tài nguyên của máy dùng chung.

Task 3 đề xuất lọc thay đổi từ commit hoặc PR theo đường dẫn. Thay đổi backend, schema, seed, dependency server, plan/CSV và cấu hình đo kích hoạt smoke và phép đo phù hợp. PR chạy smoke rồi lặp Load ba lần, còn Stress và Endurance dành cho lịch đêm. Mỗi lượt khởi động SUT với SQLite sạch và tài khoản giả được đăng ký lại.

Cờ regression lấy trung vị của ba p95 theo từng label. Dung sai đề xuất là giá trị lớn hơn giữa **4 ms và 25% p95 baseline**. Biên độ quan sát lớn nhất là **3,55 ms** giữa hai lượt Load, **1 ms** giữa ba lượt Stress toàn lượt, **3 ms** riêng bậc Stress 144 VU và **1 ms** giữa các cửa sổ Endurance. Baseline sẽ được đo trên runner mục tiêu và chỉ cập nhật sau khi xác nhận kết quả trên commit đã merge. Đề xuất chưa được kiểm chứng trên CI runner. [Thiết kế](Continuous_Perf_Testing.md) · [Sơ đồ A4](Continuous_Perf_Testing_Flow.png) · [Script tái tính biên độ p95](evidence/t07/recompute_noise.py)

## 5. Agent Skill

Agent Skill được rút ra sau khi hoàn tất các lượt đo chính, từ quy trình dựng backend sạch, provision tài khoản, chạy JMeter và đối chiếu JTL của T02–T06, cùng quy tắc regression ở T07A. T04 và T05 đã tạo kết quả bằng quy trình thực thi riêng trước khi skill này ra đời. Skill đóng gói hướng dẫn, tài liệu tham khảo và ba script để lặp lại các bước đó. [Agent Skill](skills/eshop-perf-testing/SKILL.md)

T07B dùng đường dẫn skill tường minh để chạy smoke local **2 VU trong 30 giây** qua login, search, detail, cart và checkout. Lượt chạy ghi **35 sample, 1,32 req/s, p95 gộp 13,80 ms và 0 lỗi**, với **6 checkout** khớp SQLite theo mã đơn và người dùng. Analyzer tái tính khớp dashboard của smoke và bốn lượt đã lưu ở T04/T05. Comparator trả WARN khi đầu vào là một lượt smoke khác profile Load T04. Các nhánh PASS, WARN và FAIL cũng được kiểm bằng JSON tổng hợp. [Lệnh chạy và đối chiếu](evidence/t07/skill-run/Run.md)

Phần kiểm chứng T07B qua wrapper của skill phát tải smoke Load. Stress, Spike và Endurance được đối chiếu từ JTL lưu sẵn ở bước này. Baseline năm lượt trên runner mục tiêu, chạy CI và tự nhận diện skill khi không nêu đường dẫn chưa được kiểm. [Runbook hai video](demo/README.md)

Lượt quay Video 2 ngày 01/12/2026 dùng chat Codex mới và đường dẫn skill tường minh. Agent dựng backend sạch, cấp 16 tài khoản, chạy smoke 2 VU trong 30 giây và tự đối chiếu. Kết quả có **35 sample, 1,32 req/s, p95 gộp 17,00 ms, 0 lỗi và 6 checkout** khớp SQLite. Comparator trả WARN vì mới có một lượt và khác profile. [Analyzer](evidence/t07/video2-run/analysis.txt) · [Đối chiếu](evidence/t07/video2-run/verification.json) · [So baseline](evidence/t07/video2-run/baseline-check.txt)

## 6. Video demo

| Video | Link YouTube unlisted |
| --- | --- |
| Video 1 – Task 1 | [https://youtu.be/5QoFFSI82P0](https://youtu.be/5QoFFSI82P0) (6 phút 19 giây) |
| Video 2 – Agent Skill | [https://youtu.be/6lYtei63SjQ](https://youtu.be/6lYtei63SjQ) (4 phút 58 giây) |

Ba lượt trong Video 1 chạy live ngày 30/11/2026 và dùng để minh họa. Số liệu chính thức của bài là bộ T04. Phần chờ khi phát tải đã được rút ngắn lúc dựng.

| Lượt trong Video 1 | Request | RPS | p95 (ms) | Lỗi | Đơn khớp SQLite |
| --- | ---: | ---: | ---: | ---: | ---: |
| Load | 542 | 3,68 | 9 | 0 | 106 |
| Stress | 20.218 | 169,91 | 10 | 0 | 3.986 |
| Spike | 7.792 | 52,35 | 12 | 0 | 1.499 |

## Phụ lục AI

### AI Critique

AI dựng plan JMeter nhanh và tính số liệu khá chuẩn, nhưng nhiều lần chọn sai điều cần đo. Bản Load đầu đặt `stopthread` khi có lỗi, nên VU sẽ giảm dần và tải thực tế thấp hơn cấu hình. Pilot đầu chạy trên Java 25 thoát mã 0 dù JTL không có mẫu HTTP nào. Ở Stress và Spike, AI chọn trần 24 và 18 VU rồi tắt listener, chưa có số đo chứng minh mức đó tạo áp lực. Khi thăm dò lại, 144 VU với think-time 300–600 ms đạt 304,45 request/giây mà vẫn chưa thấy điểm bão hòa.

Phần phân tích log cho thấy một kiểu thiên lệch khác. AI kết luận Spike hồi phục sau khoảng 6 giây dựa trên p95 gộp. Tách theo label, Search ở cửa sổ đó là 4 ms, vượt ngưỡng 3,6 ms, và mốc xác nhận theo từng label là 35 giây. AI cũng đề xuất rút ngắn transaction Checkout, trong khi route chỉ chạy một lệnh INSERT.

AI bỏ sót vì nó kiểm cú pháp và mã thoát trước khi kiểm dữ liệu sinh ra. Nó suy từ mẫu thiết kế phổ biến thay vì đọc mã SUT, và chỉ thấy JTL mà không thấy RAM của máy dùng chung. Prompt ban đầu cũng chưa nêu tiêu chí hồi phục theo từng label.

Nguyên tắc tôi rút ra là mỗi kết luận phải truy về được raw log, đối chiếu với SQLite và mã nguồn. Tôi cần yêu cầu số đo thăm dò trước khi duyệt tham số, tách số liệu theo label và pha, và ghi rõ giới hạn khi bằng chứng chưa đủ.

### Mandatory Disclosure

I use AI tools for the following tasks,

- Đọc đề, đối chiếu yêu cầu và chuẩn bị cấu trúc bộ nộp HW05 (T00).
- Đối chiếu đặc tả, xác định workflow, kiểm thử smoke và ghi cấu hình môi trường (T01).
- Thiết kế và hiệu chỉnh các plan JMeter cho Load, Stress và Spike (T02–T03).
- Tạo CSV dữ liệu tổng hợp và script đăng ký tài khoản thử (T02–T03).
- Thiết kế và chạy Endurance ở 32 VU, xác định ngưỡng ổn định từ 15 phút giữ tải (T05).
- Chạy pilot, thăm dò và các lượt đo chính bằng JMeter CLI (T02–T05).
- Tạo dashboard, thu CPU/RAM, tính lại số liệu JTL và đối chiếu đơn trong SQLite (T04–T05).
- Phân tích hai JTL ở chat riêng, rồi tính lại chỉ số và kiểm đề xuất tối ưu theo mã SUT (T06).
- Đề xuất luồng continuous performance testing, tính biên độ p95 từ các lượt local và vẽ sơ đồ để in A4 (T07A).
- Đóng gói Agent Skill, viết script chạy và đọc JTL, kiểm chứng workflow bằng smoke local và soạn kịch bản quay demo (T07B).
- Soạn và sửa tài liệu kiểm thử, báo cáo và hồ sơ AI theo review (T00–T07B).
- Soạn runbook và script demo, chạy smoke trong Video 2 (Codex, Claude).
- Review output của Codex, đề xuất quyết định và soạn phần lớn prompt gửi Codex ở T00–T07B (Claude).
- Hoàn thiện bộ nộp T08 gồm sửa tài liệu, tái hiện FR-02, kết xuất report view, soạn và đăng Issue, dựng nháp AI Critique, xuất PDF, commit và đóng ZIP (Claude).

Công cụ AI đã dùng là OpenAI Codex và Claude Code. Các lượt trao đổi được ghi trong [Prompt Log Codex](ai/PromptLog.md) và [Prompt Log Claude](ai/PromptLog_Claude.md). Đánh giá từng sản phẩm nằm trong [AI Audit Report](ai/AI_Audit_Report.md), khai báo và cam đoan trong [AI Disclosure](ai/AI_Disclosure.md).
