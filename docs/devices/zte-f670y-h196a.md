# Hồ Sơ Kỹ Thuật: ZTE ZXHN F670Y / F671Y / F670L, F6600P / F6601P / F6600M & H196A

<a id="zte-f6600p-f6601p"></a>

## 1. Dòng GPON ONT Wi-Fi 6: ZTE ZXHN F6600P, F6601P & F6600M

- **Đặc điểm:** Modem quang GPON Wi-Fi 6 **AX3000** phổ biến trên các gói NETVT / MESHVT của Viettel (`F6600M` là biến thể Mesh cùng họ `F6600P/F6601P`), hỗ trợ EasyMesh làm Controller cho hệ thống Mesh Wi-Fi 6 (diện tích lớn >300m²).
- **Cổng kết nối:** 1x GPON SC/APC + 4x LAN Gigabit + FXS + USB.
- **OpenWrt:** **Không hỗ trợ** (khóa GPON OMCI / OLT). Khuyến nghị chuyển **Bridge Mode**.
- **Công cụ cộng đồng hỗ trợ:**
  - [`vevsvevs/zte-f6600p-exporter`](https://github.com/vevsvevs/zte-f6600p-exporter): Giải mã cấu hình Type 6, trích `GPONSN`/`GPONPWD`, mở Factory Telnet tạm thời và đóng gói lại XML.
  - [`msartawi/openrouterdesk`](https://github.com/msartawi/openrouterdesk): Ứng dụng Windows local-first quản lý chỉ-đọc an toàn cho ZTE F6600P.

---

<a id="zte-f670y-f671y"></a>

## 2. Dòng GPON ONT Wi-Fi 5: ZTE ZXHN F670Y, F671Y & F670L

- **Đặc điểm:** Modem quang GPON Wi-Fi 5 AC1200 phổ biến thế hệ trước; `F670Y`/`F671Y` hỗ trợ EasyMesh khi ghép cặp với node ZTE H196A.
- **Cảnh báo:** Không flash OpenWrt lên các dòng ONT này vì sẽ làm mất xác thực GPON OMCI với OLT. Khuyến nghị chạy **Bridge Mode**.
- **Công cụ cộng đồng hỗ trợ:**
  - **Giải mã/mã hóa `config.bin` đa dòng ZTE ZXHN:** [`mkst/zte-config-utility`](https://github.com/mkst/zte-config-utility).
  - **Reboot từ xa 1-click (F670Y / F671Y):** [`vulieumang/remote-reboot-modem-viettel`](https://github.com/vulieumang/remote-reboot-modem-viettel) (Chrome Extension, Node.js, PHP).
  - **Tự động cập nhật Cloudflare DDNS & Port Forwarding trên ONT Viettel:** [`longlong7211/AutoUpdateDNS`](https://github.com/longlong7211/AutoUpdateDNS), [`ShindouAris/portForwarding-auto-change--Viettel-router-only-`](https://github.com/ShindouAris/portForwarding-auto-change--Viettel-router-only-).

---

<a id="zte-h196a"></a>

## 3. Dòng Mesh Wi-Fi 5: ZTE ZXHN H196A (Home WiFi 5)

- **Bẫy Revision phần cứng:** `H196A` tồn tại biến thể dùng chipset **Realtek (`RTL8197F` + `RTL8812BRHF`)** và các biến thể khác tùy thị trường/lô hàng.
- **Khả năng chạy OpenWrt:** Rất hạn chế trên bản Realtek do driver switch/Wi-Fi đóng.
- **Khuyến nghị thực tế:** Giữ firmware gốc (hoặc bản unlock firmware ZTE) để vận hành ở chế độ **Access Point / Mesh phụ** với độ ổn định cao; nếu muốn chạy OpenWrt/ImmortalWrt đầy đủ tính năng, ưu tiên chuyển sang dòng **SDMC NR3053** hoặc **Viettel 32X6 (MediaTek MT7981B)**.
