# Hồ Sơ Kỹ Thuật: Viettel / DASAN (DZS) H646GM-V, H640W / H646W / H640DW / H646EW / H660GM & W520ce

## 1. DASAN (DZS) H646GM-V (GPON ONT Wi-Fi 5)

**DASAN (DZS) H646GM-V** là dòng Modem quang GPON ONT chuẩn Wi-Fi 5 AC1200 (1 cổng quang SC/APC, 4 cổng LAN Gigabit, 1 cổng USB 2.0) phổ biến trên hạ tầng FTTH Viettel, sử dụng giao diện Web UI nền Vue.

- **Không cài OpenWrt:** Thiết bị phụ thuộc chip GPON và xác thực OLT.
- **Vận hành tối ưu:** Chuyển sang **Bridge Mode** (liên hệ kỹ thuật Viettel hoặc cấu hình qua tài khoản quản trị nếu được cấp quyền) và đẩy lưu lượng PPPoE về router OpenWrt chuyên dụng.

## 2. Các dòng DASAN khác trên mạng Viettel

- **DASAN H640W / H646W / H640DW / H646EW / H660GM (ONT GPON):** Các biến thể ONT GPON của DASAN triển khai từ thế hệ Wi-Fi 4 (2.4G) tới Wi-Fi 5 (2 băng tần), đều dùng stack GPON đóng, không hỗ trợ OpenWrt; khuyến nghị chạy **Bridge Mode** hoặc đổi lên ONT Wi-Fi 6/7 nếu dùng gói băng thông cao.
- **DASAN W520ce (Mesh Wi-Fi 5):** Node phụ Home WiFi chuẩn AC1200 thế hệ cũ, không có port OpenWrt ổn định; khuyến nghị dùng ở chế độ AP phụ kéo dây LAN.

## 3. Giám sát thông số quang & mạng bằng Prometheus / Grafana (`H646GM-V`)

Kho [`binhnlt/viettel-dasan-exporter`](https://github.com/binhnlt/viettel-dasan-exporter) cung cấp Prometheus exporter **chỉ-đọc (read-only)** kết nối qua HTTPS JSON API của modem H646GM-V, giúp theo dõi liên tục mà không can thiệp firmware:

- Công suất thu/phát quang (**Optical Rx/Tx Power**, cảnh báo sớm suy hao dây nhảy quang).
- Nhiệt độ module quang (Transceiver Temperature).
- Lưu lượng gói tin / băng thông trên các cổng WAN, LAN và Wi-Fi.
- Danh sách thiết bị đang cấp phát DHCP.
