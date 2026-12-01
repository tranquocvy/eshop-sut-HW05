# Video 2 — Agent Skill

**Mục tiêu bản dựng khoảng 06:00.** Video có ba phần: giới thiệu thiết kế của skill, giao việc cho agent bằng một prompt, rồi xem kết quả agent tạo ra. Mình không gõ từng lệnh chạy test. Agent tự đọc skill và chạy. Đề không đặt thời lượng tối thiểu cho video này, chỉ yêu cầu trình bày từ đầu đến cuối cách dùng skill trên trọn vẹn một workflow. Có thể cắt thời gian agent chờ hoặc cài dependency.

Lời nói chia thành các ý ngắn, giữ thuật ngữ tiếng Anh. Chỗ có `[ ]` thì đọc số thật trên màn hình, không đọc số của lượt cũ.

## Chuẩn bị trước khi bấm quay

- [ ] Đã có Python 3.10+, Git, Node/npm, Temurin 17, JMeter 5.6.3 (dưới `../.runtime/tools` theo [hướng dẫn Load](../Load_Plan.md)), PowerShell 7, OBS Studio, Codex và trình duyệt.
- [ ] Đóng ứng dụng dư để chừa khoảng 3 GiB RAM trước khi mở OBS. Kiểm lại sau khi OBS mở, tối thiểu **1.536 MiB**. Chạy `python hw05/demo/demo.py check` để thấy JMeter **5.6.3**, Temurin **17**, cổng **3000 trống**. Nếu báo thiếu RAM hoặc cổng bận, dùng mục **Nếu lỗi**.
- [ ] **Chạy thử một lần trước khi quay**, gồm cả bước agent tự cài dependency (`npm ci`), để cache sẵn và biết agent mất bao lâu. Xóa thư mục kết quả của lần chạy thử, hoặc dùng tên thư mục khác khi quay.
- [ ] OBS: **Settings → Video** đặt Base và Output **1920 × 1080**, FPS **30**. **Sources → + → Display Capture** chọn đúng màn quay. Chữ trong editor và terminal 18–20 pt. Recording Path `D:\Workspace\SoftwareTesting\HW05\.runtime\demo`. Bật Do not disturb, chọn mic và thử thu 10 giây, nghe lại.
- [ ] Bố cục: **chat Codex** chiếm khoảng 60% bên trái, **Task Manager** khoảng 40% bên phải ở tab **Details**, bật cột **Name, PID, CPU, Memory**. Chưa biết PID trước khi quay: agent sẽ in PID của `node.exe` ở cảnh 3, lúc đó mới lọc theo PID. Mở sẵn **editor** có file `hw05/skills/eshop-perf-testing/SKILL.md` để chiếu ở phần đầu. Chiếu xong chuyển lại chat Codex.
- [ ] Mở Codex ở repo bằng **chat mới**, rỗng, không còn lịch sử cũ. Không dán sẵn prompt vào ô nhập trước khi quay.
- [ ] Cổng 3000 phải trống và không còn Node demo cũ. Mở runbook ở màn phụ hoặc bản in.

Khi checklist đủ, bấm **Start Recording** trong OBS rồi vào cảnh 1.

## 1. Giới thiệu và thiết kế của skill

- **[THỜI GIAN]** 00:00–01:30
- **[LÀM]**
  1. Mở file `hw05/skills/eshop-perf-testing/SKILL.md` trong editor, đặt ở đầu file rồi cuộn xuống từng bước.
  2. Mở cây thư mục `hw05/skills/eshop-perf-testing/` để thấy `references/` và `scripts/`.
- **[NÓI]**
  - Mình là Trần Quốc Vỹ, MSSV 23120410. Đây là Agent Skill `eshop-perf-testing` cho performance testing EShop.
  - Phần đầu file có `name` và `description`. Description cho agent biết khi nào dùng skill: chạy một profile bằng JMeter hoặc phân tích file JTL có sẵn.
  - Workflow gồm 5 bước: chọn chế độ, chuẩn bị lượt độc lập với Node mới và SQLite sạch, cấp tài khoản rồi chạy JMeter non-GUI, tính lại số liệu từ JTL, và so với baseline để báo cáo.
  - Thư mục `references` có hai file: `eshop.md` mô tả workflow 5 endpoint và tham số, `analysis.md` định nghĩa RPS và p95.
  - Thư mục `scripts` có `run_profile.ps1` để chạy JMeter, `analyze_jtl.py` để tính lại số liệu, và `compare_baseline.py` để so baseline.
  - Workflow phủ đủ ba endpoint group: login là auth-heavy, search và product detail là read-heavy, add to cart và checkout là transactional.
  - Skill được đúc kết sau khi mình chạy xong T04 và T05, rồi mình thử lại bằng một smoke mới.
- **[PHẢI THẤY]** Frontmatter `eshop-perf-testing`, năm bước đánh số, thư mục `references` (2 file) và `scripts` (3 file).

## 2. Giao việc cho agent bằng một prompt

- **[THỜI GIAN]** 01:30–02:15
- **[LÀM]** Chuyển về chat Codex mới, dán **một prompt** này rồi gửi:

  `Dùng skill eshop-perf-testing tại hw05/skills/eshop-perf-testing/SKILL.md. Đọc file này và hai file references. Chạy một smoke trên EShop loopback: 2 VU, ramp 5 giây, tổng 30 giây qua login, search, product detail, add to cart, checkout. Dựng backend và SQLite mới, tính đủ tài khoản, dùng đúng script của skill và lưu kết quả vào một thư mục mới dưới ../.runtime/demo. Trước mỗi bước, in ra một dòng "Bước N: <việc sắp làm>" rồi mới làm, và sau mỗi bước in một dòng kết quả. Ngay khi backend lên, in PID của node.exe, rồi chờ 20 giây trước khi phát tải để mình lọc Task Manager theo PID. Cuối cùng báo số sample, RPS, p95 từng label, lỗi, số order khớp SQLite và kết quả so baseline.`
- **[NÓI]**
  - Mình giao việc bằng một prompt, chỉ nói mục tiêu và đường dẫn skill, không hướng dẫn từng lệnh.
  - Đây là smoke 2 VU chạy 30 giây đi qua cả năm bước, đủ để kiểm skill chạy từ đầu đến cuối.
  - Mình yêu cầu agent in từng bước ra chat để người xem theo dõi được agent đang làm gì.
  - Mình giữ Task Manager bên phải. Khi agent in PID của Node, mình lọc theo PID đó để thấy đúng process của backend khi phát tải.
- **[PHẢI THẤY]** Prompt đã gửi, agent bắt đầu đọc `SKILL.md` và hai file `references`.

## 3. Agent chạy theo skill

- **[THỜI GIAN]** 02:15–04:15
- **[LÀM]**
  1. Theo dõi chat Codex. Nếu Codex hỏi duyệt lệnh, duyệt rồi nói rõ đang duyệt lệnh nào. Cắt khoảng chờ nếu agent mất lâu cài dependency.
  2. Khi agent in dòng PID của `node.exe`, copy số PID, dán vào ô tìm kiếm của Task Manager (tab Details) rồi giữ nguyên. Khi JMeter chạy, xóa bộ lọc, gõ `java` để thấy thêm process JMeter.
- **[NÓI]**
  - Agent đang đọc `SKILL.md` và hai file `references`, đúng bước 1 của skill.
  - Bước 2: agent dựng backend mới và SQLite sạch, kiểm 5 sản phẩm, 0 order, 0 lockout, rồi in PID của `node.exe`.
  - Mình dán PID đó vào ô tìm kiếm của Task Manager để chỉ còn đúng process backend. Agent chờ 20 giây nên kịp lọc.
  - Bước 3: agent tính số account. Với 2 VU, ramp 5 giây, tổng 30 giây thì cần 16 dòng, rồi provision và chạy `run_profile.ps1`.
  - Khi JMeter chạy, bên phải Task Manager thấy process Java của JMeter và Node của backend. Smoke chỉ 2 VU nên CPU thấp.
  - Bước 4: agent chạy `analyze_jtl.py` trên file JTL vừa tạo để tính RPS và p95 theo từng label.
- **[PHẢI THẤY]** Chat cho thấy agent đọc skill, dựng backend, provision 16 tài khoản, chạy `run_profile.ps1`, rồi chạy `analyze_jtl.py`. Task Manager thấy `java.exe` và `node.exe` hoạt động trong lúc phát tải. Smoke chạy 30 giây, dự kiến khoảng 28–45 sample.

## 4. Xem kết quả agent báo

- **[THỜI GIAN]** 04:15–05:30
- **[LÀM]**
  1. Cuộn chat đến báo cáo cuối của agent.
  2. Mở file `index.html` trong thư mục `dashboard` của lượt agent vừa chạy (đường dẫn nằm trong báo cáo), cuộn tới bảng **Statistics**.
- **[NÓI]**
  - Đây là báo cáo cuối của agent. Mình đọc số trên màn hình: [sample] sample, [RPS] RPS, p95 Checkout [ms] ms, [lỗi] lỗi.
  - Agent đối chiếu [số order] order thành công với SQLite, và quick check của database là ok.
  - Mình mở HTML dashboard sinh từ đúng file JTL đó. Số sample ở Total khớp báo cáo của agent. Dashboard và analyzer dùng chung một nguồn dữ liệu.
  - Phần so baseline: agent báo WARN vì mình mới có một smoke. So regression cần baseline cùng profile và đủ ba lượt độc lập.
- **[PHẢI THẤY]** Báo cáo có sample, RPS, p95 theo label, lỗi, order khớp SQLite và dòng WARN về baseline. Dashboard Statistics có Total và năm label, số mẫu khớp báo cáo.

## 5. Kết

- **[THỜI GIAN]** 05:30–06:00
- **[LÀM]** Quay lại chat Codex để câu kết nằm trên màn hình.
- **[NÓI]**
  - Tóm lại: skill giúp agent chạy lại một profile từ môi trường sạch đến số liệu có thể kiểm chứng.
  - Giới hạn: skill được đúc kết sau khi chạy xong T04 và T05, chưa dùng để tạo các kết quả đó. Lượt demo là smoke ngắn, chạy local trên một máy.
  - Phần baseline năm lượt và chạy trên CI mới là đề xuất, mình chưa chạy thật.
  - Mình kết thúc demo skill tại đây, cảm ơn thầy cô đã xem.
- **[PHẢI THẤY]** Chat Codex còn hiện báo cáo của agent.

## Nếu lỗi

| Dấu hiệu | Xử lý rồi quay lại |
| --- | --- |
| **Agent không đọc skill hoặc làm sai bước** | Dừng agent, mở chat mới và dán lại prompt ở cảnh 2. Không gõ lệnh thay cho agent trong lúc quay. Cắt đoạn lỗi khi dựng. |
| **Cổng 3000 bận** | Chạy `Get-NetTCPConnection -State Listen -LocalPort 3000` và đọc cột **OwningProcess**. Dừng đúng Node của lượt trước rồi chạy lại. Kiểm bằng `python hw05/demo/demo.py check`. |
| **JTL không có mẫu hoặc báo Java sai** | Kiểm Temurin 17 và JMeter 5.6.3 theo [Load Plan](../Load_Plan.md). Java 25 từng khiến Groovy báo `Unsupported class file major version 69` dù exit code 0. Chạy lại với thư mục kết quả mới. |
| **Login 401/403/423 hoặc hết dòng CSV** | Dừng lượt, đóng Node, để agent dựng lại backend và SQLite sạch rồi cấp đủ tài khoản. Không chỉnh lockout trong repo. |
| **Thiếu RAM hoặc cảnh bị dừng** | Đóng ứng dụng dư, kiểm RAM tối thiểu 1.536 MiB, rồi chạy lại từ prompt. |
| **Agent chạy quá lâu (cài `npm ci`, chờ duyệt)** | Chạy thử trước để cache sẵn. Khi quay, cắt khoảng chờ nhưng giữ đoạn JMeter phát tải live và Task Manager. |
| **Task Manager không thấy tiến trình** | Xóa bộ lọc, lọc theo tên `node` hoặc `java`, hoặc sắp theo cột CPU. |

## Sau khi quay

Bấm **Stop Recording** trong OBS sau câu kết.

1. Đóng Node còn chạy của lượt agent (nếu có), rồi chạy `python hw05/demo/demo.py check` để thấy cổng 3000 trống.
2. Xem lại bản dựng khoảng **6 phút**. Kiểm có thấy cả `SKILL.md`, prompt, quá trình agent chạy, báo cáo và dashboard. Nghe lại lời thuyết minh tiếng Việt và âm thanh.
3. Đăng YouTube ở chế độ **Unlisted / Không công khai**. Kiểm link bằng cửa sổ riêng tư. Dán link vào ô **Video 2 – Agent Skill** trong [README.md](../README.md) và [Report.md](../Report.md).
4. Nếu dùng AI trong lúc quay hoặc xử lý output, ghi ngày, prompt, kết quả và thời lượng thật vào [Prompt Log](../ai/PromptLog.md) khi cập nhật hồ sơ. Giữ video thô và kết quả lượt quay dưới `../.runtime/demo`.
