# [FR-02] Tài khoản bị khóa sau 2 lần đăng nhập sai và khóa 180 giây

**Issue:** [tranquocvy/eshop-sut-HW05, Issue 1](https://github.com/tranquocvy/eshop-sut-HW05/issues/1) · **Loại:** functional bug · **Mức độ:** High · **SUT:** EShop backend `85af3ba`, Node.js, SQLite, `http://127.0.0.1:3000`

## Các bước tái hiện

1. Khởi động backend với SQLite sạch và đăng ký một tài khoản mới.
2. Gọi `POST /api/login` với mật khẩu đúng để làm đối chứng.
3. Gọi `POST /api/login` với mật khẩu sai hai lần liên tiếp.
4. Gọi lại với mật khẩu đúng ngay sau đó, rồi ở giây 36, 179 và 183 tính từ đầu lượt.

Chạy lại bằng `python hw05/evidence/issue/fr02_repro.py --db <database.sqlite> --output <file.json>`.

## Kết quả mong đợi theo FR-02

- Mỗi lần đăng nhập sai tăng bộ đếm đúng 1 đơn vị.
- Tài khoản bị khóa khi sai từ 3 lần liên tiếp.
- Thời gian khóa là 30 giây.

## Kết quả thực tế ngày 02/12/2026

| Giây | Thao tác | HTTP | `login_attempts` | Khóa |
| ---: | --- | ---: | ---: | --- |
| 0,4 | Mật khẩu đúng | 200 | 0 | Không |
| 0,7 | Mật khẩu sai lần 1 | 401 | 2 | Không |
| 1,0 | Mật khẩu sai lần 2 | 401 | 4 | Có |
| 1,3 | Mật khẩu đúng | 403 | 4 | Có |
| 36,3 | Mật khẩu đúng, đã quá 30 giây | 403 | 4 | Có |
| 179,4 | Mật khẩu đúng, chưa đủ 180 giây khóa | 403 | 4 | Có |
| 183,4 | Mật khẩu đúng, đã quá 180 giây khóa | 200 | 0 | Không |

## Nguyên nhân trong mã nguồn

`backend/server.js` dòng 54 cộng 2 vào `login_attempts`. Dòng 56–57 khóa khi bộ đếm từ 3 và đặt thời hạn 180.000 ms.

## Ảnh hưởng

Người dùng bị khóa sớm hơn một lần và lâu hơn 150 giây so với đặc tả. Khi đo tải, một tài khoản fixture nhập sai hai lần sẽ trả 403 trong 180 giây và làm sai tỷ lệ lỗi của lượt đo.

## Bằng chứng

![Terminal tái hiện FR-02](fr02_repro_terminal.png)

[Dữ liệu từng bước](fr02-repro.json) · [Script tái hiện](fr02_repro.py)
