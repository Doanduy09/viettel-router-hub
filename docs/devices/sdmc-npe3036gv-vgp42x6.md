# Hồ Sơ Kỹ Thuật: SDMC NPE3036GV & Viettel vGP-42X6V1 (ONT Quang Wi-Fi 6)

> [!CAUTION]
> **KHÔNG NHẦM LẪN VỚI SDMC NR3053 HOẶC VIETTEL 32X6!**
> **SDMC NPE3036GV** và **Viettel vGP-42X6V1** là **Modem quang ONT** (có cổng cáp quang GPON/XGS-PON), khác hoàn toàn với router thuần không cổng quang (`NR3053`, `32X6`). **Tuyệt đối không nạp ảnh OpenWrt/ImmortalWrt của NR3053/32X6 lên NPE3036GV hay vGP-42X6V1.**

<a id="sdmc-npe3036gv"></a>

## 1. SDMC NPE3036GV (Modem ONT GPON/XGS-PON Wi-Fi 6 AX3000)

- **Nhà sản xuất:** SDMC (OEM cho Viettel các gói NETVT / MESHVT / PRO)
- **WAN quang:** Tương thích **GPON / XGS-PON**
- **Wi-Fi:** **Wi-Fi 6 AX3000** (2.4 GHz ~574 Mbps + 5 GHz ~2402 Mbps), hỗ trợ MU-MIMO, OFDMA, WPA3
- **Cổng mạng:** 4x LAN Gigabit (10/100/1000 Mbps) + cổng quang SC/APC (tùy phiên bản có FXS)
- **OpenWrt:** **Không hỗ trợ** (driver quang OMCI độc quyền)

<a id="viettel-vgp-42x6v1"></a>

## 2. Viettel vGP-42X6V1 (Modem ONT GPON Wi-Fi 6 EasyMesh)

- **Vai trò:** Modem quang GPON Wi-Fi 6 thế hệ nâng cấp từ dòng `vG-421WD`, đóng vai trò **EasyMesh Controller** ghép trực tiếp với node phụ **`vAP-32X6V1` (Viettel 32X6)**
- **Phần cứng xác thực (cộng đồng):** SoC **EcoNet EN7523**, **512 MiB RAM**, **128 MiB SPI-NAND** (nguồn: [`realldz/econet-42x6-openwrt`](https://github.com/realldz/econet-42x6-openwrt))
- **Wi-Fi:** **Wi-Fi 6 AX3000** băng tần kép (802.11ax)
- **Cổng mạng:** 1x GPON SC/APC + 4x LAN Gigabit
- **OpenWrt:** Có port cộng đồng độc lập thử nghiệm [`realldz/econet-42x6-openwrt`](https://github.com/realldz/econet-42x6-openwrt) chạy được Ethernet & Wi-Fi, nhưng **đường quang GPON/OMCI không hoạt động** (không thể dùng làm ONT quang chính sau khi flash). Không thuộc pipeline MediaTek/Qualcomm của `Duydoan-IPQ-MDT`.

## 3. Khuyến nghị vận hành

- Giữ nguyên phân vùng quang, **tuyệt đối không can thiệp flash** nếu không có bản backup đầy đủ `LOID/SLID` và `GPON SN`.
- Chuyển ONT sang **Bridge Mode**, tắt Wi-Fi tích hợp nếu đã có hệ thống Mesh/Router OpenWrt phía sau (`SDMC NR3053`, `Viettel 32X6`, `Xiaomi AX3000T`, `JDCloud AX6600`...).
