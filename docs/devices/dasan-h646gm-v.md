# Hồ Sơ Kỹ Thuật: Viettel / DASAN (DZS) H646GM-V (GPON ONT)

## 1. Tổng quan

**DASAN (DZS) H646GM-V** là dòng Modem quang GPON ONT chuẩn Wi-Fi 5 AC1200 (1 cổng quang SC/APC, 4 cổng LAN Gigabit, 1 cổng USB 2.0) phổ biến trên hạ tầng FTTH Viettel, sử dụng giao diện Web UI nền Vue.

- **Không cài OpenWrt:** Thiết bị phụ thuộc chip GPON và xác thực OLT.
- **Vận hành tối ưu:** Chuyển sang **Bridge Mode** (liên hệ kỹ thuật Viettel hoặc cấu hình qua tài khoản quản trị nếu được cấp quyền) và đẩy lưu lượng PPPoE về router OpenWrt chuyên dụng.

## 2. Giám sát thông số quang & mạng bằng Prometheus / Grafana

Kho [`binhnlt/viettel-dasan-exporter`](https://github.com/binhnlt/viettel-dasan-exporter) cung cấp Prometheus exporter **chỉ-đọc (read-only)** kết nối qua HTTPS JSON API của modem H646GM-V, giúp theo dõi liên tục mà không can thiệp firmware:

- Công suất thu/phát quang (**Optical Rx/Tx Power**, cảnh báo sớm suy hao dây nhảy quang).
- Nhiệt độ module quang (Transceiver Temperature).
- Lưu lượng gói tin / băng thông trên các cổng WAN, LAN và Wi-Fi.
- Danh sách thiết bị đang cấp phát DHCP.
