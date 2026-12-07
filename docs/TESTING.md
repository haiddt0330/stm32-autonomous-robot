# Kiểm thử và giới hạn

## Cách chạy

Cần Python 3.10+, compiler g++/C++17 và Node.js nếu kiểm tra web. Test không kết nối BLE, ST-Link hoặc điều khiển động cơ. Có thể đặt biến môi trường `CXX` bằng đường dẫn tới compiler; trên Windows công cụ cũng tìm WinLibs đã cài qua WinGet.

| Lệnh | Phạm vi |
|---|---|
| `python tools/run_host_tests.py --suite pairs` | 180 lượt: 5 cặp × 3 độ lệch × 3 mô hình bánh × LOC bật/tắt × hình học bật/tắt |
| `python tools/run_host_tests.py --suite core` | Bộ lọc ToF |
| `python tools/run_host_tests.py --suite web` | Mô phỏng JavaScript và frame telemetry từ C++ đi qua parser JavaScript |
| `python tools/run_host_tests.py --suite v5` | 5 biến thể build V5 × 3 mô hình bánh: giữ xe, đổi tuyến và NO_STOP |
| `python tools/run_host_tests.py --suite legacy` | Static-route tại 400/700 CPS, chế độ no-lock, V1–V4 và V4 tích hợp né |
| `python tools/run_host_tests.py` | Toàn bộ các nhóm trên |

`--log logs/test` lưu đầy đủ đầu ra từng lượt kiểm tra; các kịch bản static-route tương ứng còn xuất CSV. `--cps 400` hoặc `700` thu hẹp tốc độ static-route. `--no-web` bỏ qua web ở bộ đầy đủ. Thiếu Node.js khi đã yêu cầu kiểm tra web được báo lỗi, không âm thầm bỏ qua.

Mã thoát: `0` đạt, `1` có test/build thất bại, `2` thiếu compiler hoặc tham số không hợp lệ. Một chương trình C++ có thể chứa nhiều phép kiểm tra; số `checks` cuối lệnh là số lượt gọi chương trình/kịch bản, không phải tổng số assertion.

## Kết quả ngày 08/12/2026

Môi trường: Windows, Python 3.12, WinLibs g++, Node.js và PlatformIO 6.2.0. Không nạp phần cứng trong đợt dọn dự án này.

- **Build V5:** đạt; flash 65.168/65.536 B, RAM 13.824/20.480 B. Đây là kích thước của working tree có thay đổi MPU dùng encoder dự phòng đã có trước khi dọn dự án.
- **Năm cặp vật cản:** 12/12 lượt chương trình đạt, tương ứng 180 lượt mô phỏng. Kiểm tra về đích, độ hở thân xe dương, nằm trong sân, chọn đúng tuyến và tăng tốc ở cả hai đoạn thẳng.
- **Sơ đồ:** năm cặp tại tọa độ danh định đều về đích trong mô hình mặc định, khe nhỏ nhất được báo 12,1 mm; cặp có ô số 4 dùng P4. Sơ đồ không biểu diễn toàn bộ ma trận 180 lượt.
- **Bộ kiểm thử gốc trước khi refactor:** V1–V5, no-lock, ToF và web đạt; còn 16 lỗi static-route lịch sử. Parser telemetry đạt 57 phép kiểm tra.

**Sau refactor:** bộ đầy đủ đạt **141/157 lượt kiểm tra**, còn đúng 16 lỗi static-route như trước; không phát sinh lỗi mới trong các nhóm đã chạy. Bộ V5 đạt 15/15 lượt chương trình trên ba mô hình bánh. Đã giải nén ZIP bàn giao và chạy lại `core` (1/1) cùng `web` (2/2) thành công; đã kiểm tra liên kết tài liệu và render SVG để xem bố cục. Cả năm quỹ đạo SVG giữ nguyên dữ liệu so với bản trước, chỉ thay đổi vị trí các khung.

## Lỗi lịch sử đã tái hiện

Ở mỗi tốc độ 400 và 700 CPS, static-route đạt 44/52 kịch bản. Tám lỗi giống nhau ở hai tốc độ:

| Kịch bản | Điều kiện đang thất bại |
|---|---|
| `route`, `wrap`, `random14`, `random15`, `random16`, `random17` | Assertion về việc log đầu không chứa trạng thái `STRAIGHT` / `ALIGN` |
| `motor`, `stiction` | Sai lệch đồng bộ bánh vượt ngưỡng 8 mm trong test |

Không bỏ assertion hoặc biến các lỗi này thành PASS. Chúng thuộc bộ điều khiển lịch sử, cần một đợt sửa hành vi riêng và kiểm chứng trên xe.

## CI

`.github/workflows/ci.yml` chạy `core`, `pairs`, `web` và build V5 khi push/pull request. Chạy workflow thủ công còn chạy bộ hồi quy đầy đủ, vì vậy sẽ báo thất bại nếu 16 lỗi lịch sử vẫn tồn tại. Log được lưu thành artifact ngay cả khi test lỗi. Workflow đã được thêm vào nguồn; cần push để GitHub thực thi lần đầu.

## Giới hạn bằng chứng

- Toàn bộ V5 trong báo cáo này là mô phỏng hoặc build. Chưa có kết quả chạy thực tế V5.
- Ba mô hình bánh gồm lý tưởng (trễ 0,12 s, gain 1,0), đáp ứng ước lượng từ log (0,22 s, 0,55) và pin đầy (0,22 s, 0,85). Mô hình có tên `measured-response` vẫn là mô phỏng.
- Kiểm thử cặp dùng độ lệch đối xứng −10/0/+10 mm quanh tọa độ giả định. Không suy rộng thành né được mọi vị trí vật cản.
- Các nhóm sai số lớn có thể về đích nhưng vẫn chạm hộp. Một test NO_STOP đạt chỉ chứng minh các điều kiện mà test đó kiểm tra, không bảo đảm không va chạm.
- Kích thước thân xe, vị trí cảm biến, độ phản xạ, pin và trượt bánh cần đo trên xe thật. Phần STM32 đọc cảm biến/ngắt/PWM không được mô phỏng đầy đủ bởi bộ test bộ điều hướng.
