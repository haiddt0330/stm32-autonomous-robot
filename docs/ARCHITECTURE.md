# Kiến trúc

## Phạm vi hệ thống

Xe hai bánh vi sai dùng STM32F103C8T6 (Blue Pill), encoder hai bánh, gyro MPU, bốn VL53L0X và driver động cơ. Firmware xây dựng bằng Arduino framework trên PlatformIO. Trình duyệt nhận telemetry qua BLE UART hoặc cổng Serial.

Sân được khai báo trong `include/map_config.h`: 1.800 × 1.200 mm, vùng cấm ở giữa, vật cản cố định và các vị trí có thể có hộp. Tọa độ trên sân dùng mm; hướng 90° tương ứng chiều +Y. Dữ liệu tuyến đẩy tay và tuyến dự phòng được lưu riêng khỏi bộ xử lý điều hướng.

## Đọc V5 theo thứ tự

| File trong `src/ne_vat_can_v5/` | Vai trò |
|---|---|
| `ne_vat_can_v5.cpp` | Khởi tạo phần cứng, đọc cảm biến/lệnh, cập nhật trạng thái, điều khiển bánh và gửi telemetry |
| `v5_core.h` | Bộ xử lý C++ không phụ thuộc Arduino: theo tuyến, phân loại vật, đánh giá né, định vị và bù bộ lái |
| `v5_config.h` | Ngưỡng ToF, kích thước xe, tốc độ, hệ số điều khiển và các cờ tính năng |
| `v5_route.h` | Các điểm của tuyến chính |
| `v5_map.h` | Chuyển bản đồ sân sang hệ tọa độ odometry |
| `v5_detour.h` | Khai báo các tuyến dự phòng và gắn tuyến vào bộ điều hướng |

Luồng một vòng điều khiển: đọc encoder/MPU/ToF → cập nhật pose và độ mới của cảm biến → bộ điều hướng chọn mục tiêu/tốc độ → vòng điều khiển bánh xuất PWM → phát dữ liệu và sự kiện. Phần cứng và thuật toán tách nhau để test có thể dùng lại trực tiếp bộ điều hướng.

## Các quyết định chính

- **Bám tuyến:** dùng sai số hướng, vị trí mục tiêu phía trước và độ cong tuyến; V5 bổ sung bù đáp ứng chênh tốc độ hai bánh và dự báo hướng.
- **Vật đã biết / vật lạ:** đối chiếu khoảng cách ToF với vật trong bản đồ; xác nhận qua nhiều mẫu trước khi chọn tuyến cho cặp vật cản.
- **Né:** thử cung hai phía hoặc lệch nhẹ trong giới hạn bản đồ. Khi nhận biết ô số 4 trong bài năm cặp, xe chọn P4 vòng phía trên rồi đi xuống hành lang phải.
- **Tiến liên tục:** cấu hình chính `NO_STOP=1` ưu tiên bò và rẽ khi bị cản. Đây là một lựa chọn hành vi có giới hạn va chạm, không phải bảo đảm tránh được mọi vật.
- **Dữ liệu quan sát:** telemetry dùng chung để dashboard không phải cấu hình lại mỗi khi đổi firmware. Cấu trúc frame và checksum ở [UNIVERSAL_TELEMETRY.md](UNIVERSAL_TELEMETRY.md).

## Mô phỏng và công cụ

`test/ne_vat_can_v5_sim.h` mô phỏng chuyển động và cảm biến. `ne_vat_can_v5_detour.cpp` kiểm tra chọn tuyến, độ hở thân xe, biên sân và tốc độ ở đoạn thẳng. Cờ `--trace-pairs` xuất vị trí hộp và các điểm đường đi; `tools/plot_v5_pairs.py` đọc dữ liệu này để tạo SVG, tránh khai báo tọa độ hộp lần thứ hai trong Python.

`tools/host_tools.py` tìm compiler, tạo môi trường chạy và giới hạn thời gian thực thi. `tools/run_host_tests.py` khai báo các biến thể theo dữ liệu và dùng chung một quy trình build/chạy/báo cáo. Test chạy trong thư mục tạm; chỉ ghi log khi được yêu cầu.

## Các bản lịch sử

V1–V4 và V4 tích hợp né được giữ độc lập vì đã có các mốc chạy trên xe. Việc dọn công cụ không gộp bộ điều khiển của các phiên bản này vào V5. Danh mục env và kết quả lịch sử: [CODE_NE_VAT_CAN.md](CODE_NE_VAT_CAN.md).
