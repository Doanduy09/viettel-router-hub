# Hồ Sơ Kỹ Thuật: Các Dòng ONT Đời Cũ & Router/Mesh Phụ Triển Khai Trên Hạ Tầng Viettel

Trang này tổng hợp các dòng thiết bị đời cũ (Wi-Fi 4 / Wi-Fi 5 GPON ONT) và các lô thiết bị phân phối theo khu vực (Nokia ONT, TP-Link Aginet Mesh) trong phạm vi danh mục `data/devices.json` (cập nhật 2026-12-04).

---

<a id="zte-f608-f600w"></a>

## 1. ZTE ZXHN F608 & ZTE ZXHN F600W (GPON ONT Đời Cũ)

- **Vai trò:** Các dòng Modem quang GPON 1 băng tần (2.4 GHz Wi-Fi 4) đời đầu của hạ tầng FTTH Viettel.
- **Đặc điểm phần cứng:** 1x GPON SC/APC, 4x LAN (100 Mbps / 1 Gbps tùy mã lô), RAM 64–128 MB, Flash 16–64 MB.
- **OpenWrt:** **Không hỗ trợ** (driver quang GPON đóng nguồn và bộ nhớ thấp).
- **Khuyến nghị vận hành:**
  - Chuyển sang **Bridge Mode** nối sang router OpenWrt/ImmortalWrt (như `SDMC NR3053`, `Xiaomi 3G/3 Pro`, `IPQ60xx/807x`, `MT7981/MT7986`), hoặc liên hệ tổng đài Viettel hỗ trợ đổi sang ONT Wi-Fi 6/7 mới hơn nếu gói cước đã nâng tốc độ ≥ 300 Mbps.
  - Có thể giải mã cấu hình `config.bin` tham khảo bằng [`mkst/zte-config-utility`](https://github.com/mkst/zte-config-utility).

---

<a id="nokia-g-series-ont"></a>

## 2. Nokia G-Series GPON ONT (`G-240W-C`, `G-240W-F`, `G-140W-H`)

- **Vai trò:** Modem quang GPON phân phối ở một số khu vực/nhánh OLT Nokia (Alcatel-Lucent) và gói doanh nghiệp nhỏ.
- **Đặc điểm:** 1x GPON SC/APC, 4x LAN Gigabit, Wi-Fi 5 băng tần kép (tùy biến thể `G-240W-*` / `G-140W-*`).
- **OpenWrt:** **Không hỗ trợ** (hệ điều hành & stack quang OMCI đóng hoàn toàn).
- **Khuyến nghị vận hành:** Giữ nguyên firmware quang nhà mạng, ưu tiên chuyển **Bridge Mode** (cần bảo toàn `GPON SN` / `LOID`) và quay PPPoE trên router OpenWrt phía sau.

---

<a id="tplink-hx220-hx510-ex220"></a>

## 3. TP-Link Aginet `HX220` / `HX510` / `EX220` (Mesh & Router Wi-Fi 6)

- **Vai trò:** Các dòng Mesh Wi-Fi 6 (`HX220` AX1800, `HX510` AX3000) và router Wi-Fi 6 (`EX220` AX1800) dòng ISP Aginet được triển khai ở một số khu vực hoặc người dùng mua kèm gói cước.
- **Cảnh báo Revision cực kỳ quan trọng (`EX220`):**
  - OpenWrt upstream có profile `tplink_ex220-v1-nand` (128 MB NAND, dùng cho lô `EX220(RU)MTS Ver:1.30` tại Nga), **KHÔNG PHẢI** bản 16 MB SPI-NOR (`ex220-v1`/`v2`) phổ biến tại thị trường Việt Nam. **Tuyệt đối không flash chéo ảnh `ex220-v1-nand` lên máy SPI-NOR 16 MB.**
  - Dòng `HX220` / `HX510` dùng firmware TP-Link Aginet EasyMesh khóa chữ ký, chưa có bản OpenWrt thương mại ổn định.
- **Khuyến nghị vận hành:** Dùng ở chế độ **Access Point / EasyMesh có dây (Ethernet backhaul)** sau router chính chạy `Duydoan-IPQ-MTK`.
