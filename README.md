# STM32 Autonomous Robot

**Xe tự hành hai bánh: bám lộ trình, né vật cản và theo dõi dữ liệu trực tiếp qua trình duyệt.**

`STM32F103C8T6` · `C++ / Arduino` · `PlatformIO` · `VL53L0X` · `Encoder + MPU` · `Python` · `JavaScript`

Dự án kết hợp firmware điều khiển xe, mô phỏng C++ chạy trên máy tính và dashboard BLE/UART. Phiên bản V5 tập trung vào bù đáp ứng hai bánh, nhận diện vật cản từ bốn cảm biến ToF và chọn tuyến theo năm tổ hợp vật cản.

**Trạng thái:** V5 đang phát triển, đã có mô phỏng nhưng chưa kiểm chứng trên xe thật. V3, V4 và V4 tích hợp né được giữ làm mốc đối chiếu từ các lần chạy trước. Xem [kiểm thử và giới hạn](docs/TESTING.md).

## Demo

**Video chạy thực tế:** sẽ bổ sung sau. Khi đăng video, thêm đường dẫn tại đây theo [hướng dẫn](docs/PORTFOLIO.md).

Repository: https://github.com/haiddt0330/stm32-autonomous-robot

![Mô phỏng đường tâm xe với năm cặp vật cản](v5_five_pairs.svg)

*Sơ đồ được sinh từ mô phỏng C++, không phải video hoặc đo đạc trên xe thật. Xanh lá: đường tâm xe; cam: vật cản thêm vào; đỏ: điểm dừng. Có thể tạo lại bằng `python tools/plot_v5_pairs.py`.*

## Điểm kỹ thuật chính

- **Điều khiển chuyển động:** encoder kết hợp gyro, vòng điều khiển tốc độ bánh, bám lộ trình và bù chênh lệch đáp ứng hai bánh.
- **Nhận biết vật cản:** lọc bốn kênh VL53L0X, đối chiếu khoảng cách dự kiến theo bản đồ, phân biệt vật đã biết và vật phát sinh.
- **Lập tuyến:** đánh giá cung né, điều chỉnh ngang nhẹ và chọn tuyến dự phòng ở đoạn cuối sân; hỗ trợ năm cặp `1&2`, `1&3`, `2&3`, `1&4`, `2&4`.
- **Telemetry:** giao thức có checksum, nhận diện firmware, xem cảm biến, vị trí, sự kiện và xuất log qua giao diện web.
- **Kiểm chứng:** dùng cùng bộ xử lý điều hướng C++ trong firmware và mô phỏng; thử nhiều đáp ứng bánh, vị trí vật cản và cấu hình định vị.

## Kiến trúc

```mermaid
flowchart LR
    Sensors[Encoder / MPU / 4 ToF] --> Firmware[Firmware STM32]
    Map[Bản đồ và lộ trình] --> Core[Bộ điều hướng C++]
    Firmware <--> Core
    Firmware --> Motors[Điều khiển hai bánh]
    Firmware <-->|BLE / UART| Web[Web Monitor]
    Core --> Tests[Mô phỏng trên PC]
    Tests --> Diagram[Sơ đồ và kết quả kiểm thử]
```

Đọc [kiến trúc và luồng điều khiển](docs/ARCHITECTURE.md) để đi từ phần cứng đến thuật toán.

## Chạy nhanh

Cần **Python 3.10+**, **g++ hỗ trợ C++17**, **Node.js** cho kiểm thử web và **PlatformIO** để build STM32. Bộ test và sơ đồ không cần cắm xe. `CXX` có thể trỏ tới đường dẫn compiler nếu `g++` chưa có trong `PATH`.

```sh
# 5 cặp × 3 độ lệch × 3 mô hình bánh × 2 LOC × 2 cấu hình hình học
python tools/run_host_tests.py --suite pairs

# Bộ lọc cảm biến và giao thức firmware -> web
python tools/run_host_tests.py --suite core
python tools/run_host_tests.py --suite web

# Biên dịch firmware, không nạp phần cứng
python -m pip install -r requirements-build.txt
pio run -e ne_vat_can_v5

# Mở dashboard tại http://localhost:8000/universal_monitor.html
python -m http.server 8000 --bind 127.0.0.1 --directory tools/web
```

Dashboard dùng mã mở giao diện `2712` (khóa giao diện đơn giản). Dùng Chrome/Edge để kết nối BLE hoặc Web Serial. Khi chưa có xe, có thể xem trang mô phỏng tại `http://localhost:8000/sa_ban.html`. Mô phỏng web thuộc tuyến cũ; kiểm chứng V5 dùng bộ test C++ ở trên.

Windows có sẵn `2_MO_WEB_DIEU_KHIEN.bat`; macOS dùng `MO_WEB_MAC.command`. Hướng dẫn đấu nối, hiệu chuẩn và nạp xe: [hướng dẫn nhanh](HUONG_DAN_NHANH.txt) và [tài liệu từng phiên bản](docs/CODE_NE_VAT_CAN.md).

## Bố cục mã nguồn

| Thư mục / file | Nội dung |
|---|---|
| [`src/ne_vat_can_v5/`](src/ne_vat_can_v5/) | Firmware đang phát triển: phần cứng, bộ điều hướng, cấu hình, tuyến chính và tuyến dự phòng |
| [`src/navigation/`](src/navigation/) | Chân kết nối, encoder/IMU, cảm biến khoảng cách, lọc ToF |
| [`src/telemetry/`](src/telemetry/) | Giao thức dữ liệu dùng chung cho các firmware |
| [`include/map_config.h`](include/map_config.h) | Kích thước sân, vật cản, START và đích |
| [`test/`](test/) | Mô phỏng C++ và kiểm thử không cần phần cứng |
| [`tools/web/`](tools/web/) | Dashboard, giao thức, kết nối BLE/Serial và mô phỏng web |
| [`tools/`](tools/) | Chạy test, tạo SVG, xử lý lộ trình và phân tích log |
| [`docs/`](docs/README.md) | Kiến trúc, kiểm thử, tài liệu vận hành và lịch sử |
| [`platformio.ini`](platformio.ini) | Các cấu hình build STM32 |

Các bản V1–V4, diagnostics và `competition_legacy` được giữ để tái hiện quá trình phát triển. Bắt đầu đọc V5 tại [`v5_core.h`](src/ne_vat_can_v5/v5_core.h); thông số nằm trong [`v5_config.h`](src/ne_vat_can_v5/v5_config.h).

## Kiểm thử và giới hạn

```sh
python tools/run_host_tests.py --suite v5       # Bộ hồi quy V5 mở rộng
python tools/run_host_tests.py --log logs/test # Tất cả phiên bản + web
```

Lệnh mặc định chạy toàn bộ bài kiểm thử và trả mã lỗi nếu có ca thất bại. Các bài lịch sử còn lỗi đã biết; không nên diễn giải một nhóm test đạt thành toàn bộ dự án đạt. Báo cáo hiện tại, phạm vi CI và giới hạn hình học nằm trong [docs/TESTING.md](docs/TESTING.md).

V5 ưu tiên tiếp tục tiến khi gặp vật cản (`NO_STOP`). Trong hành lang không đủ chỗ né hoặc khi sai số lớn, xe vẫn có thể va chạm. Hình học xe, vị trí cảm biến, độ trượt và phản xạ thực tế cần được đo và kiểm chứng trên phần cứng.

## Tài liệu và nguồn tham khảo

- [Danh mục tài liệu](docs/README.md) · [Giao thức telemetry](docs/UNIVERSAL_TELEMETRY.md) · [Lịch sử V1–V5](docs/CODE_NE_VAT_CAN.md).
- [Chuẩn bị repository và thêm video demo](docs/PORTFOLIO.md) cho tài khoản GitHub `haiddt0330`.
- [Nguồn tham khảo và thư viện bên thứ ba](THIRD_PARTY_NOTICES.md). Các bản nguồn và ghi chú lịch sử được giữ để có thể đối chiếu xuất xứ.
