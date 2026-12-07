# Đưa dự án lên GitHub

Tài khoản đích: `haiddt0330`. Tên repository: `stm32-autonomous-robot`.

Repository đã đăng: https://github.com/haiddt0330/stm32-autonomous-robot

Mô tả ngắn có thể dùng:

> STM32 differential-drive robot with obstacle avoidance, C++ simulation, and a BLE/UART telemetry dashboard.

Topics: `stm32`, `embedded`, `robotics`, `obstacle-avoidance`, `platformio`, `cpp`, `telemetry`.

## Bản gọn để tải lên

Chạy tại thư mục chứa `platformio.ini`:

```sh
python tools/package_portfolio.py
```

Kết quả: `dist/stm32-autonomous-robot.zip`. Gói chứa mã nguồn, tài liệu, sơ đồ, cấu hình IDE và GitHub Actions; không chứa `.git`, `.pio`, thư viện build, log thiết bị hay cài đặt tài khoản cục bộ. Các bản firmware lịch sử vẫn có để đối chiếu và build lại.

Nếu cần đăng lại từ ZIP vào một repository trống khác, giải nén ra một thư mục mới và mở terminal ở thư mục đã giải nén (nơi có README và `platformio.ini`):

```sh
git init -b main
git add .
git commit -m "Prepare STM32 robot portfolio"
git remote add origin https://github.com/haiddt0330/stm32-autonomous-robot.git
git push -u origin main
```

Các lệnh trên dành cho thư mục giải nén mới. Repository làm việc gốc còn remote lịch sử; không cần thay hoặc đẩy đè remote đó. Nếu chọn tên repository khác, thay tên trong URL trước khi push. Git sẽ yêu cầu đăng nhập tài khoản có quyền ghi khi cần.

## Thêm video demo

1. Đăng video lên YouTube hoặc tải video vào phần mô tả trên GitHub để lấy đường dẫn.
2. Thay dòng **Video chạy thực tế: sẽ bổ sung sau** trong README bằng liên kết video.
3. Nêu đúng phiên bản/env đã chạy, cấu hình sân và ngày quay. Nếu là V4, ghi V4 để phân biệt với ảnh mô phỏng V5.

Nội dung video nên có: toàn cảnh sân và START → xe chạy trọn lượt → đoạn xử lý vật cản → dashboard/log nếu có. Ảnh sơ đồ hiện tại có thể dùng làm hình giới thiệu trước khi có video thật.

## Khi trình bày trong phỏng vấn

- Nêu bài toán: xe hai bánh cần theo tuyến trên sân hẹp và xử lý vật phát sinh.
- Giải thích một luồng cụ thể từ dữ liệu ToF, nhận diện vật, chọn tuyến đến lệnh bánh.
- Trình bày cách kiểm thử dùng lại bộ điều hướng C++ và thử ba đáp ứng bánh.
- Nêu trade-off của `NO_STOP`, sai số kích thước xe và những phần chưa đo trên phần cứng.
- Mô tả đúng phần bạn thực hiện, phần kế thừa và nguồn tham khảo trong [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).
