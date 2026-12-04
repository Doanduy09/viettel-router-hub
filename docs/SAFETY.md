# Quy Tắc An Toàn Phần Cứng & Chính Sách Bản Quyền

## 1. Phân loại rủi ro giữa Router Wi-Fi thuần và GPON ONT

| Loại thiết bị | Đại diện tiêu biểu | Có nên flash OpenWrt? | Khuyến nghị vận hành |
| :--- | :--- | :--- | :--- |
| **Router Wi-Fi / Mesh MediaTek Filogic** | SDMC NR3053, Viettel 32X6 | **Có (Khuyến nghị mạnh)** | Backup `BL2`/`FIP`/`Factory`, nạp U-Boot recovery hoặc ImmortalWrt 25.12 (`mt_wifi` + HNAT/WED) |
| **Access Point / Mesh MT7621** | Viettel vAP-120WD | **Có (Cần am hiểu UART/SSH)** | Mở SSH qua giải mã backup, backup `bootloader`/`factory`/`config` trước khi flash |
| **Mesh nhiều revision phần cứng** | ZTE H3601P, ZTE H196A | **Thận trọng cao** | Chỉ flash khi đã đọc bootlog UART xác nhận đúng SoC, PCB & chip SPI-NAND |
| **Modem quang GPON ONT** | vG-421WD, DASAN H646GM-V, ZTE F670Y/F671Y | **KHÔNG** | Giữ firmware gốc, chuyển **Bridge Mode** (cầu nối quang), dùng router OpenWrt quay PPPoE |

## 2. Các phân vùng sống còn BẮT BUỘC sao lưu (Backup)

Trước khi thực hiện bất kỳ lệnh `mtd write` hay nạp U-Boot nào:

1. **`Factory` / `ART` / `EEPROM`**: Chứa dữ liệu hiệu chuẩn sóng vô tuyến (RF calibration) và địa chỉ MAC gốc của từng máy. **Không dùng chung file Factory từ máy khác** nếu không nắm rõ offset hiệu chuẩn; mất phân vùng này sẽ làm suy hao sóng Wi-Fi hoặc mất hẳn Wi-Fi 5GHz.
2. **`BL2` & `FIP` (MediaTek MT798x) / `u-boot`**: Chứa trình khởi động cấp thấp. Hỏng `BL2` trên SPI-NAND yêu cầu tháo chip nạp lại bằng mạch nạp (CH341A/XGecu) hoặc chế độ UART boot recovery (`mtk_uartboot`).
3. **Thông số quang trên GPON ONT**: Ghi chép và lưu giữ riêng **`GPON SN`**, **`LOID` / `SLID`**, **`MAC WAN`**, **`VLAN Internet (thường là VLAN 35 tại Viettel)`** trước khi can thiệp cấu hình.

## 3. Quy tắc chuyển đổi nhánh Firmware trên Router MediaTek Filogic

- **Không tích chọn *Keep settings*** khi chuyển đổi giữa:
  - Firmware gốc Viettel ↔ OpenWrt / ImmortalWrt / KeeneticOS.
  - Bản `mt_wifi` (driver hãng MediaTek) ↔ `mt76` (driver mã nguồn mở).
  - Các thế hệ Kernel khác nhau (`Kernel 6.12` ↔ `Kernel 6.18`).
- Luôn kiểm tra `sha256sums` của file `.itb` / `.bin` trước khi nạp.

## 4. Chính sách DMCA & Bản quyền

- Kho `viettel-router-hub` **tuyệt đối không lưu trữ** firmware gốc của Viettel/ZTE/SDMC/DASAN, bootloader độc quyền, hoặc ảnh build KeeneticOS chứa proprietary blobs.
- Kho chỉ lưu trữ dữ liệu có cấu trúc (`data/*.json`), tài liệu kỹ thuật tự biên soạn, script kiểm định mã nguồn mở và liên kết tham chiếu tới các dự án cộng đồng công khai trên GitHub.
