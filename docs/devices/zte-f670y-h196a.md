# Hồ Sơ Kỹ Thuật: ZTE ZXHN F670Y / F671Y / F6600P & H196A

## 1. Dòng GPON ONT: ZTE F670Y, F671Y & F6600P

### Đặc điểm & Giới hạn
- **F670Y / F671Y:** Modem quang GPON Wi-Fi 5 AC1200, hỗ trợ EasyMesh khi ghép cặp với node ZTE H196A.
- **F6600P:** Modem quang GPON Wi-Fi 6 AX3000 (dòng tham khảo hệ sinh thái ZTE).
- **Cảnh báo:** Không flash OpenWrt lên các dòng ONT này vì sẽ làm mất xác thực GPON OMCI với OLT. Khuyến nghị chạy **Bridge Mode**.

### Công cụ cộng đồng hỗ trợ
- **Reboot từ xa 1-click (F670Y / F671Y):** [`vulieumang/remote-reboot-modem-viettel`](https://github.com/vulieumang/remote-reboot-modem-viettel) (hỗ trợ Chrome Extension, Node.js, PHP).
- **Giải mã cấu hình Type 6 & trích xuất GPON (tham khảo ZTE F6600P):** [`vevsvevs/zte-f6600p-exporter`](https://github.com/vevsvevs/zte-f6600p-exporter) — hỗ trợ giải mã cấu hình web, đọc `GPONSN`/`GPONPWD`, mở Factory Telnet tạm thời và đóng gói lại XML.
- **Tự động cập nhật Cloudflare DDNS & Port Forwarding trên ONT Viettel:** [`longlong7211/AutoUpdateDNS`](https://github.com/longlong7211/AutoUpdateDNS), [`ShindouAris/portForwarding-auto-change--Viettel-router-only-`](https://github.com/ShindouAris/portForwarding-auto-change--Viettel-router-only-).

---

## 2. Dòng Mesh Wi-Fi 5: ZTE ZXHN H196A (Home WiFi 5)

- **Bẫy Revision phần cứng:** `H196A` tồn tại biến thể dùng chipset **Realtek (`RTL8197F` + `RTL8812BRHF`)** và các biến thể khác tùy thị trường/lô hàng.
- **Khả năng chạy OpenWrt:** Rất hạn chế trên bản Realtek do driver switch/Wi-Fi đóng.
- **Khuyến nghị thực tế:** Giữ firmware gốc (hoặc bản unlock firmware ZTE) để vận hành ở chế độ **Access Point / Mesh phụ** với độ ổn định cao; nếu muốn chạy OpenWrt/ImmortalWrt đầy đủ tính năng, ưu tiên chuyển sang dòng **SDMC NR3053 (MediaTek MT7981B)**.
