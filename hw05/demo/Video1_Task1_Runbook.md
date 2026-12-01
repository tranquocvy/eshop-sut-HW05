# Video 1 — Task 1

**Mục tiêu bản dựng 15:26.** Ba lượt phát tải cộng **420 s = 7:00**, tính từ plan, gồm ramp/delay. Các mốc dưới đây chừa thời gian JVM khởi động và sinh HTML. Khi quay, bám dấu `READY`, `LIVE`, `Active` và `DONE`; nếu xử lý chậm thì kéo dài mốc. Cắt khoảng chờ trước READY và sau khi tải xong, giữ cả phần nói và ba đoạn live. Video nộp tối thiểu **6:00**.

Lời nói chia thành các ý ngắn, giữ thuật ngữ tiếng Anh, mỗi bước gom các thao tác liên quan vào một cảnh. Chỗ có `[ ]` thì đọc số thật trên màn hình ở dòng `DONE`, không đọc số của lượt cũ.

## Chuẩn bị trước khi bấm quay

- [ ] Đã có PowerShell 7, Python 3.10+, Git, Node/npm, Temurin 17, JMeter 5.6.3, OBS Studio và trình duyệt. Temurin/JMeter nằm dưới `../.runtime/tools` theo [hướng dẫn Load](../Load_Plan.md). Mở sẵn OBS, terminal, Task Manager và trình duyệt. Đóng ứng dụng dư để chừa khoảng 3 GiB RAM trước khi mở OBS. Kiểm lại sau khi OBS mở, tối thiểu 1.536 MiB.
- [ ] Terminal mở ở root repo `D:\Workspace\SoftwareTesting\HW05\eshop-sut-HW05`. Nếu chưa đúng, dán `Set-Location -LiteralPath 'D:/Workspace/SoftwareTesting/HW05/eshop-sut-HW05'`. Khi chạy một dòng bên dưới, đưa focus về terminal trái rồi dán cả dòng và Enter. Mở runbook ở màn phụ hoặc bản in.
- [ ] Trong OBS vào **Settings → Video**, đặt Base và Output **1920 × 1080**, FPS **30**. Trong **Sources → + → Display Capture**, chọn đúng màn có hai cửa sổ. Đặt terminal khoảng 60% bên trái, Task Manager khoảng 40% bên phải. Terminal chữ 18–20 pt, trình duyệt zoom 110–125% nếu cần. Xem preview OBS để chắc cả hai không đè nhau và các cột đọc được. Khi chiếu HTML/ảnh có thể dùng toàn màn rồi trả lại bố cục trước lúc phát tải.
- [ ] Mở Task Manager bằng **Ctrl+Shift+Esc**, vào **Details**, bấm phải tiêu đề cột → **Select columns**. Để thấy **Name, PID, CPU, Memory (active private working set)** hoặc cột **Memory** tương đương. Lọc bằng **PID** do bước `prepare` in, kiểm hàng đúng là `node.exe`. Xóa PID cũ ở mỗi cảnh. Nếu giao diện không tìm bằng PID, sắp theo PID và chọn đúng hàng.
- [ ] Bật Do not disturb, đóng cửa sổ có dữ liệu cá nhân và chọn mic trong **Settings → Audio → Mic/Auxiliary Audio**. Nhìn thanh Mic/Aux trong Audio Mixer khi nói. Bấm **Start Recording**, đọc thử 10 giây, bấm **Stop Recording**, mở clip thử và nghe lại. Kiểm không có nhạc/tiếng ứng dụng lấn. Đặt **Settings → Output → Recording Path** tới `D:\Workspace\SoftwareTesting\HW05\.runtime\demo`. Có thể quay MKV rồi remux MP4 trong OBS.
- [ ] Chạy `python hw05/demo/demo.py check`. Phải thấy JMeter **5.6.3**, Temurin **17**, cổng **3000 trống** và lịch tải. Tên Windows trên máy đo là **GOYOONJUNG**. `tranquocvy` là tên trình bày, giữ nguyên hostname Windows. Nếu lệnh báo cổng bận hoặc thiếu RAM, dùng mục **Nếu lỗi** trước khi quay.
- [ ] Chuẩn bị lại từng cảnh bằng lệnh `prepare` của cảnh đó. Lệnh dựng bản sao backend mới, dùng SQLite seed sạch, đăng ký lại tài khoản giả, kiểm **5 sản phẩm, 0 đơn, 0 lockout/bộ đếm**. Giữ kết quả dưới `../.runtime/demo`, mỗi lần thử có thư mục mới.

Các khoảng sample/RPS chỉ giúp nhận ra lượt bất thường, dựa trên đối chiếu lượt nộp và diễn tập. Khi đọc số, nói đúng giá trị ở dòng `DONE`, không đọc giá trị của lượt cũ. Với đoạn HTML, mở bảng Statistics để đối chiếu.

Khi checklist đã đủ, bấm **Start Recording** trong OBS rồi vào bước 1.

## 1. Mở đầu, nhận diện máy và phần cứng

- **[THỜI GIAN]** 00:00–00:56
- **[LÀM]**
  1. `hostname`
  2. `python hw05/demo/demo.py show hardware`
  3. Đóng cửa sổ xem ảnh bằng nút X, quay về terminal.
- **[NÓI]**
  - Mình là Trần Quốc Vỹ, MSSV 23120410. Trong video này mình demo performance testing cho EShop bằng JMeter.
  - Mình chạy lại ba plan Load, Stress, Spike. Mỗi lượt dùng Node mới và SQLite sạch, kết quả lưu riêng cho lần quay này.
  - Terminal bên trái, Task Manager bên phải để nhìn đúng process Node của backend.
  - Đây là ảnh dxdiag: Dell G15 5520, CPU i7-12700H, 16 GB RAM. Tên máy Windows là GOYOONJUNG.
  - JMeter và backend chạy chung một máy nên dùng chung CPU và RAM. Mình sẽ nhắc lại giới hạn này ở phần kết.
- **[PHẢI THẤY]** `hostname` ra `goyoonjung` hoặc `GOYOONJUNG`. Ảnh `hardware_dxdiag_20261130_102029Z.png` mở được, đọc rõ `System Manufacturer/Model`, `Processor`, `Memory`. Cửa sổ bên phải đang ở Details.

## 2. Load: dựng backend và lọc PID

- **[THỜI GIAN]** 00:56–01:31
- **[LÀM]**
  1. `python hw05/demo/demo.py prepare Load`
  2. Dán PID ở dòng `READY Load` vào ô tìm kiếm của Task Manager Details.
- **[NÓI]**
  - Mình bắt đầu bằng backend mới và SQLite sạch: 5 sản phẩm, 0 order, 0 lockout.
  - Mình đăng ký 1.250 tài khoản giả cho Load, đủ để mỗi vòng lặp dùng một account riêng, không bị lockout.
  - Bây giờ mình lọc Task Manager theo đúng PID mà terminal vừa in, để theo dõi CPU và RAM của backend trong lúc JMeter phát tải.
- **[PHẢI THẤY]** `READY Load`, `fixture 1250 (need 204)`, `products 5`, `orders 0`, `locks 0`, PID mới. Task Manager chỉ còn đúng hàng `node.exe` có PID khớp terminal. Cắt phần chờ provision trước READY nếu dài.

## 3. Load: chạy 150 giây

- **[THỜI GIAN]** 01:31–04:21
- **[LÀM]** `python hw05/demo/demo.py run Load`
- **[NÓI]**
  - **Khi bắt đầu:** Mình chạy JMeter ở chế độ CLI non-GUI, Java 17, heap 384 MB để tiết kiệm RAM cho máy dùng chung.
  - **Khi bắt đầu:** Load có 6 VU, tức 6 virtual user, ramp-up 30 giây, tổng 150 giây. Think time 1 đến 2 giây trước mỗi request cho giống người dùng thật.
  - **Khoảng giây 30:** Mỗi VU lặp lại workflow 5 bước: login, search, product detail, add to cart, checkout. Dòng Active đã đủ 6 luồng.
  - **Khoảng giây 30:** Mỗi vòng dùng một account từ CSV, token và product ID lấy từ response của bước trước.
  - **Giữa lượt:** Đây là tải cơ sở. Bên phải, CPU và RAM của Node thấp. Cột CPU chỉ là giá trị tức thời, số đo chính xác nằm trong CSV tài nguyên.
  - **Giữa lượt:** Checkout ghi order vào SQLite, còn giỏ hàng nằm trong RAM của Node, nên mỗi lượt mình dùng một process mới.
  - **Khi DONE:** Mình đọc số trên màn hình: [sample] request, [RPS] RPS, p95 [p95] ms, [lỗi] lỗi. Số checkout thành công khớp với số order trong SQLite.
- **[PHẢI THẤY]** Khoảng giây 30 thấy `Active: 6`. DONE dự kiến 450–650 sample, 3–5 req/s, p95 trong khoảng 0–100 ms và 0 lỗi. Đọc số thật; nếu có lỗi, dùng mục Nếu lỗi.

## 4. Load: xem dashboard và listener

- **[THỜI GIAN]** 04:21–05:31
- **[LÀM]**
  1. `python hw05/demo/demo.py show Load`
  2. Cuộn tới bảng **Statistics**.
  3. Đóng tab dashboard vừa xem.
  4. `python hw05/demo/demo.py listener Load`
  5. Bấm vào ô **Filename**, nhấn **Enter** để nạp JTL.
  6. Đóng cửa sổ JMeter GUI. Nếu hiện hộp **Save?**, bấm **No**.
- **[NÓI]**
  - Đây là HTML dashboard sinh từ đúng file JTL vừa chạy. Trong Statistics, số sample khớp dòng DONE.
  - Có năm label cho năm bước, mỗi label có p95 và error rate. Mình dùng bảng này để thấy bước nào chậm nhất, thường là checkout.
  - Listener thứ nhất của mình là Summary Report. Mình nạp lại cùng file JTL và đối chiếu số mẫu, throughput, error theo label với dashboard.
  - Summary Report tập trung vào số tổng hợp nhanh, còn p95 mình đọc ở dashboard.
  - Mình đóng viewer, không lưu, để trả RAM cho lượt sau.
- **[PHẢI THẤY]** Dashboard có năm label và `Total`, cột số mẫu khớp DONE. Viewer có `Summary Report` được chọn, Filename kết thúc bằng `results/run.jtl`, `TOTAL` khớp lượt Load. GUI đóng, terminal và Task Manager còn mở.

## 5. Stress: dựng backend và lọc PID

- **[THỜI GIAN]** 05:31–06:01
- **[LÀM]**
  1. `python hw05/demo/demo.py prepare Stress`
  2. Dán PID ở dòng `READY Stress` vào ô tìm kiếm của Task Manager Details.
- **[NÓI]**
  - Mình dựng lại backend và SQLite sạch cho Stress, 0 order, 0 lockout.
  - Stress có nhiều VU hơn và think time ngắn hơn nên cần nhiều tài khoản hơn. Mình đăng ký 7.500 tài khoản giả.
  - Mình đổi filter Task Manager sang PID mới để cột CPU và RAM theo đúng backend của lượt Stress.
- **[PHẢI THẤY]** `READY Stress`, `fixture 7500 (need 6984)`, `orders 0`, `locks 0`, PID mới. Hàng `node.exe` trùng PID Stress.

## 6. Stress: chạy 120 giây

- **[THỜI GIAN]** 06:01–08:16
- **[LÀM]** `python hw05/demo/demo.py run Stress`
- **[NÓI]**
  - **Khi bắt đầu:** Stress chạy 120 giây, chia 4 bậc, mỗi bậc 30 giây. Mình bắt đầu từ 24 VU, think time 300 đến 600 ms, workflow vẫn là 5 bước.
  - **Giây 30–60:** Lên 48 VU. Mình nhìn dòng Active ở terminal và so với CPU, RAM của đúng PID Node bên phải.
  - **Giây 60–90:** 96 VU, mức trung gian để so số request và độ trễ trước khi lên đỉnh.
  - **Giây 90–120:** 144 VU, là trần thử nghiệm mình chọn theo RAM của máy dùng chung. Dữ liệu này chưa xác lập được điểm bão hòa của backend.
  - **Khi DONE:** Mình đọc số trên màn hình: [sample] request, [RPS] RPS, p95 [p95] ms, [lỗi] lỗi.
- **[PHẢI THẤY]** Thấy các bậc 24, 48, 96, 144 khi ổn định. DONE dự kiến 16.000–24.000 sample, 130–205 req/s, p95 trong khoảng 0–100 ms và 0 lỗi. Giữ hình thấy rõ `Active: 144` và hàng Node.

## 7. Stress: xem dashboard và listener

- **[THỜI GIAN]** 08:16–09:26
- **[LÀM]**
  1. `python hw05/demo/demo.py show Stress`
  2. Cuộn tới bảng **Statistics**.
  3. Đóng tab dashboard vừa xem.
  4. `python hw05/demo/demo.py listener Stress`
  5. Bấm vào ô **Filename**, nhấn **Enter** để nạp JTL.
  6. Đóng cửa sổ JMeter GUI. Nếu hiện hộp **Save?**, bấm **No**.
- **[NÓI]**
  - Dashboard này lấy từ JTL Stress vừa tạo. Mình xem p95 theo từng bước, nhất là checkout vì bước đó ghi order vào SQLite.
  - P95 toàn lượt gộp cả bốn bậc. Khi phân tích bậc cuối mình xem riêng cửa sổ 144 VU.
  - Listener thứ hai là Aggregate Report, có p90, p95, p99 và throughput theo label.
  - Mình đọc dòng checkout và dòng Total, đối chiếu với dashboard vừa chiếu rồi đóng viewer.
- **[PHẢI THẤY]** Dashboard Stress có `Total` của lượt mới, mỗi label có cột `95th pct`. Viewer có `Aggregate Report`, các cột percentile có dữ liệu, tổng mẫu khớp. GUI đóng.

## 8. Spike: dựng backend và lọc PID

- **[THỜI GIAN]** 09:26–09:56
- **[LÀM]**
  1. `python hw05/demo/demo.py prepare Spike`
  2. Dán PID ở dòng `READY Spike` vào ô tìm kiếm của Task Manager Details.
- **[NÓI]**
  - Với Spike mình lại bắt đầu từ Node mới và SQLite sạch, 0 order, 0 lockout.
  - Lượt này cần gần 3.000 tài khoản theo lịch tải, nên mình đăng ký 3.000 tài khoản giả.
  - Mình kiểm PID Spike khớp giữa terminal và Task Manager rồi mới phát tải.
- **[PHẢI THẤY]** `READY Spike`, `fixture 3000 (need 2868)`, `orders 0`, `locks 0`, PID mới. Hàng `node.exe` đúng PID Spike.

## 9. Spike: chạy 150 giây

- **[THỜI GIAN]** 09:56–12:46
- **[LÀM]** `python hw05/demo/demo.py run Spike`
- **[NÓI]**
  - **Khi bắt đầu:** Spike chạy 150 giây. Nền là 6 VU, think time 300 đến 600 ms, giữ nguyên ở cả nền, đỉnh và sau đỉnh.
  - **Khoảng giây 30:** Đây là mức nền để so sánh sau khi tải được hạ xuống. Mình giữ cả terminal và Task Manager trong khung để thấy phản ứng của process Node.
  - **Khoảng giây 60:** Nhóm burst thêm 138 luồng, đưa tổng lên 144 VU, đỉnh kéo dài khoảng 20 giây. Mình nhìn Active và tỷ lệ lỗi ở terminal.
  - **Sau giây 80:** Tải về lại 6 VU. Ở kết quả đã nộp mình đánh giá hồi phục bằng p95 từng endpoint và tỷ lệ lỗi, đạt tiêu chí sau 35 giây kể từ lúc burst dừng. Lần quay này mình chỉ đọc số tại chỗ.
  - **Khi DONE:** Mình đọc số trên màn hình: [sample] request, [RPS] RPS, p95 [p95] ms, [lỗi] lỗi.
- **[PHẢI THẤY]** Thấy `Active: 6 → 144 → 6`. DONE dự kiến 6.000–9.500 sample, 40–65 req/s, p95 trong khoảng 0–100 ms và 0 lỗi.

## 10. Spike: xem dashboard và listener

- **[THỜI GIAN]** 12:46–14:06
- **[LÀM]**
  1. `python hw05/demo/demo.py show Spike`
  2. Cuộn tới bảng **Statistics**.
  3. Đóng tab dashboard vừa xem.
  4. `python hw05/demo/demo.py listener Spike`
  5. Bấm vào ô **Filename**, nhấn **Enter** để nạp JTL, rồi bấm `Display Graph`.
  6. Đóng cửa sổ JMeter GUI. Nếu hiện hộp **Save?**, bấm **No**.
- **[NÓI]**
  - Dòng Total của dashboard Spike gộp cả pha nền, đỉnh và hồi phục, nên mình biết biến động nằm ở đoạn đỉnh, không phải toàn lượt.
  - Listener thứ ba là Response Time Graph, vẽ độ trễ theo thời gian cho từng label.
  - Đồ thị này là mean, không phải p95. Mình dùng nó để thấy hình dạng biến động ở đoạn đỉnh, còn p95 đọc ở dashboard.
  - Đến đây mình đã dùng đủ ba loại listener: Summary Report, Aggregate Report và Response Time Graph.
- **[PHẢI THẤY]** Dashboard Spike có số mẫu tổng khớp DONE. Viewer có `Response Time Graph`, có trục thời gian và các đường theo label. GUI đóng.

## 11. Endurance (bằng chứng đã lưu) và kết

- **[THỜI GIAN]** 14:06–15:26
- **[LÀM]**
  1. `python hw05/demo/demo.py show endurance-image`
  2. `python hw05/demo/demo.py show endurance-csv`
  3. `python hw05/demo/demo.py show endurance-html`
  4. Cuộn tới bảng **Statistics**.
- **[NÓI]**
  - Endurance mình đã chạy đủ 15 phút ở T05, nên chiếu lại bằng chứng để video tập trung vào ba lượt live.
  - Ảnh giữa lượt: 32 VU, Task Manager thấy process Node cùng lúc.
  - CSV tài nguyên: working set của Node đỉnh 64,21 MiB, slope khoảng +0,02 MiB mỗi phút, không có dấu hiệu memory leak. Số đo này thuộc đúng máy dùng chung.
  - Dashboard T05: 19.333 request, 0 lỗi, throughput ổn định 21,26 RPS ở pha giữ tải 32 VU.
  - Giới hạn: JMeter và backend chạy chung máy, Load chỉ 6 VU, 144 VU là trần theo RAM chứ chưa phải điểm bão hòa.
  - Mình kết thúc phần demo Task 1 tại đây, cảm ơn thầy cô đã xem.
- **[PHẢI THẤY]** Ảnh `Endurance_mid_20261119_124538.png` có `Active: 32` và PID Node. CSV đỉnh Node 64,21 MiB. Dashboard T05 có `19.333` sample và `0%` lỗi. Toàn lượt gồm ramp là 21,06 req/s, còn 21,26 là số riêng pha giữ tải.

## Nếu lỗi

| Dấu hiệu | Xử lý rồi quay lại |
| --- | --- |
| **Cổng 3000 bận** | Chạy `Get-NetTCPConnection -State Listen -LocalPort 3000` và đọc cột **OwningProcess**. Nếu đó là Node demo của cảnh trước, chạy `python hw05/demo/demo.py stop <cảnh>` với đúng tên cảnh. Nếu do terminal của Vỹ chạy backend riêng, dừng chính terminal đó bằng Ctrl+C. Khi chưa biết PID thuộc ứng dụng nào, giữ tiến trình đó và xác định chủ trước. Kiểm lại bằng `python hw05/demo/demo.py check`. |
| **Sai Java, heap hoặc JTL không có mẫu** | Kiểm lại Temurin 17 và JMeter 5.6.3 theo [Load Plan](../Load_Plan.md). Wrapper giữ heap tối đa 384 MiB. Đóng GUI JMeter xem lại, tab nặng và ứng dụng dư, chạy lại `check`. Java 25 từng khiến Groovy báo `Unsupported class file major version 69` dù exit code 0. Đọc `console.log` và `results/jmeter.log` ở thư mục lượt lỗi rồi chạy lại từ `prepare`. |
| **Fixture bị khóa hoặc login 401/403/423** | Dừng lượt lỗi bằng Ctrl+C nếu script chưa dừng. Chạy `stop` cho đúng cảnh rồi `prepare` lại để reset Node, SQLite và bộ đếm. Chỉ quay tiếp khi thấy `orders 0`, `locks 0` và đủ fixture. Giữ log lượt lỗi để đối chiếu, không chỉnh lockout trong repo. |
| **Hết dòng CSV** | Giữ `console.log` và `jmeter.log`, xem thông báo EOF. Dùng CSV gốc với đủ 7.500 dòng, chạy lại `prepare`. Các số T04 cần đủ là Load 1.250, Stress 7.500, Spike 3.000; smoke Skill 16. Nếu plan hoặc dữ liệu bị đổi, khôi phục đúng bản nộp trước khi quay. |
| **Task Manager thiếu cột hoặc không thấy Node** | Đổi sang **Details**, bấm phải tiêu đề cột và bật **PID, CPU, Memory**. Xóa bộ lọc, lấy PID mới từ dòng `READY`, đối chiếu với hàng `node.exe`. Quay lại cả cảnh live nếu phần tải đã qua khi màn hình chưa thấy Node. |
| **Thiếu RAM hoặc cảnh bị dừng** | Đóng cửa sổ JMeter GUI và tab dashboard dư, giải phóng RAM. Mốc bảo vệ của lượt là RAM dưới 1.536 MiB hoặc CPU máy từ 90% trong 10 giây liên tiếp. Sau khi xử lý, kiểm lại rồi `prepare` lại. |
| **Dashboard hoặc listener mở nhầm dữ liệu** | Với dashboard dùng `show <cảnh>` để mở đúng lượt vừa chạy. Với listener dùng `listener <cảnh>` rồi bấm Filename và nhấn Enter để nạp JTL. Nếu trường Filename chưa nạp mẫu, dùng **Browse…** chọn `results/run.jtl` của lượt vừa chạy. Với Response Time Graph bấm **Display Graph**. |

Khi quay lại cảnh lỗi, dừng clip hoặc đánh dấu lỗi, rồi cắt từ trước dòng `LIVE` của lượt hỏng đến trước cảnh đã sửa. Quay lại trọn đoạn `prepare` → PID → `LIVE` → `DONE` → dashboard/listener của **cùng một lượt**. Giữ log ngoài Git. Chỉ cắt thời gian chờ dựng dữ liệu hoặc sinh dashboard, giữ các pha phát tải live theo trình tự.

## Sau khi quay

Bấm **Stop Recording** trong OBS sau câu kết.

1. Lượt `run` tự dừng Node của cảnh đó. Nếu dừng giữa chừng, dùng `python hw05/demo/demo.py stop Load`, `python hw05/demo/demo.py stop Stress` hoặc `python hw05/demo/demo.py stop Spike` theo cảnh đang quay. Chạy lại `python hw05/demo/demo.py check` để thấy TCP 3000 trống. Đóng cửa sổ viewer JMeter đã mở.
2. Phát lại video từ đầu đến cuối. Độ dài ít nhất **6:00**; bản dựng mẫu khoảng **15:26**, có giọng Vỹ bằng tiếng Việt, âm rõ. Trong đoạn live phải thấy CLI và Task Manager **Details** cùng khung, PID của `node.exe` và các cột CPU/RAM đọc được. So khớp dashboard với dòng `DONE` và kiểm các đoạn minh họa lưu sẵn được ghi đúng là bằng chứng cũ.
3. Đăng trên YouTube ở chế độ **Unlisted / Không công khai**. Mở link bằng cửa sổ riêng tư để kiểm có thể xem được. Dán vào ô **Video 1 – Task 1** trong [README.md](../README.md) và [Report.md](../Report.md).
4. Nếu có dùng AI để giúp quay, phân tích hoặc sửa, ghi ngày, nội dung hỗ trợ và link/thời lượng thật vào [Prompt Log](../ai/PromptLog.md) khi cập nhật hồ sơ. Giữ video thô và kết quả lượt quay dưới `../.runtime/demo`.
