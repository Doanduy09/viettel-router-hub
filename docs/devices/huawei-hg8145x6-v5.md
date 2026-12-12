# Hồ Sơ Kỹ Thuật: Huawei OptiXstar HG8145X6 (Wi-Fi 6), EchoLife HG8145V5 / WA8021V5 & Đời Cũ (HG8045A5 / HG8245H / HG8245W5)

<a id="huawei-hg8145x6"></a>

## 1. Huawei OptiXstar HG8145X6 / HG8145X6-10 / HG8145X6-12 (ONT Wi-Fi 6)

- **Vai trò:** Modem quang GPON Wi-Fi 6 AX3000 rất ổn định được Viettel cấp cho các gói cước tốc độ cao (NETVT / MESHVT).
- **Wi-Fi:** Wi-Fi 6 băng tần kép AX3000 (802.11b/g/n/ac/ax), hỗ trợ Huawei Smart Mesh / EasyMesh tùy firmware nhà mạng.
- **Cổng kết nối:** 1x GPON SC/APC + 4x LAN Gigabit + 1x FXS + 1x USB 2.0 (tùy biến theo lô Viettel).
- **OpenWrt:** **Không hỗ trợ** (SoC HiSilicon GPON đóng nguồn).
- **Công cụ giám sát cộng đồng (Chỉ-đọc / An toàn):**
  - [`Scydact/homeassistant-huawei-ont`](https://github.com/Scydact/homeassistant-huawei-ont): Tích hợp theo dõi Huawei ONT `HG8145X6-10` vào Home Assistant.
  - [`EnochT14/ontwatch`](https://github.com/EnochT14/ontwatch): Dashboard tự host giám sát tín hiệu quang, WAN/PPPoE, lưu lượng theo SSID và danh sách thiết bị cho `HG8145X6`.

<a id="huawei-hg8145v5-wa8021v5"></a>

## 2. Huawei EchoLife HG8145V5 / HG8145V5-20 (ONT Wi-Fi 5)

- **Vai trò:** Modem quang GPON Wi-Fi 5 AC1200 phổ biến thế hệ trước (2 ăng-ten ngoài).
- **Cổng kết nối:** 1x GPON + 4x LAN Gigabit + 1x FXS + 1x USB.
- **OpenWrt:** **Không hỗ trợ.** Khuyến nghị chuyển **Bridge Mode** giao việc quay PPPoE cho router OpenWrt.

## 3. Huawei WA8021V5 (Home WiFi Mesh Wi-Fi 5)

- **Vai trò:** Node phụ mở rộng vùng phủ sóng Home WiFi chuẩn Wi-Fi 5 AC1200 đi kèm các gói Mesh cũ của Viettel.
- **Cổng kết nối:** Cổng Gigabit hỗ trợ kéo dây Ethernet backhaul giữa các node.
- **OpenWrt:** **Không hỗ trợ** (chipset HiSilicon đóng nguồn). Nên giữ firmware gốc chạy ở chế độ AP/Mesh phụ.

<a id="huawei-hg8045-hg8245"></a>

## 4. Huawei EchoLife HG8045A5 / HG8245H / HG8245W5 (GPON ONT Đời Cũ)

- **Vai trò:** Các dòng GPON ONT thế hệ trước của Huawei phân phối rộng rãi trên mạng Viettel (`HG8045A5` 2.4G Wi-Fi 4, `HG8245H` 4x GbE + FXS Wi-Fi 4, `HG8245W5` Wi-Fi 5 AC1200).
- **OpenWrt:** **Không hỗ trợ** (SoC HiSilicon GPON đóng nguồn).
- **Khuyến nghị:** Giữ nguyên firmware quang để chạy **Bridge Mode** (bảo toàn PLOAM/GPON SN) kết nối tới router chính chạy `Duydoan-IPQ-MTK`.
