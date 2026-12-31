# Viettel Router Hub — Kho Tổng Hợp Firmware, Unlock & Tự Động Hóa Router Viettel

Kho lưu trữ trung tâm (Single Source of Truth) do **DOANDUY (`Doanduy09`)** tổng hợp, chuẩn hóa dữ liệu theo từng **phiên bản phần cứng (Hardware Revision)** cho các dòng **Router Wi-Fi, Home WiFi Mesh và GPON ONT của Viettel**.

> **Nguyên tắc dữ liệu & pháp lý:** Kho này **không** lưu trữ binary firmware độc quyền, dump ROM gốc nhà mạng hoặc proprietary blobs (tránh rủi ro DMCA). Thông số thiết bị Viettel (Wi-Fi 4 / Wi-Fi 5 / Wi-Fi 6 / Wi-Fi 7 XGS-PON trong `data/devices.json`, kèm liên kết DTS tới `Duydoan-IPQ-MDT`) và danh mục kho GitHub (`data/repos.json`) được kiểm tra schema, mức bằng chứng và đồng bộ bảng bằng CI (`scripts/catalog.py --check`). Metadata sao/fork đồng bộ qua GitHub GraphQL API.

**Quy mô danh mục:** <!-- CATALOG_COUNTS_START -->
18 dòng thiết bị (24 revision) và 36 kho GitHub
<!-- CATALOG_COUNTS_END -->

---

## ⚠️ Quy Tắc Sống Còn Trước Khi Can Thiệp Router Viettel

Xem hướng dẫn đầy đủ tại [`docs/SAFETY.md`](docs/SAFETY.md):

1. **Xác minh đúng Revision phần cứng:** Cùng tên model (`H3601P`, `H196A`, `F670Y`) nhưng khác lô sản xuất có thể khác SoC, chip Wi-Fi hoặc chip Flash (`SPI-NOR` vs `SPI-NAND`). Flash nhầm revision sẽ gây **hard brick**.
2. **Bắt buộc backup các phân vùng sống còn trước khi flash:**
   - Router MediaTek Filogic (`NR3053`, `32X6`): `BL2`, `FIP`, `Factory` (chứa hiệu chuẩn RF Wi-Fi & địa chỉ MAC — mất `Factory` sẽ yếu/mất sóng Wi-Fi vĩnh viễn).
   - Router MediaTek Ramips (`vAP-120WD`): `u-boot`, `config`, `factory` (xem bảng MTD tại [`viettel-vap-120wd.md`](docs/devices/viettel-vap-120wd.md)).
   - Modem GPON ONT (`vG-421WD`, `H646GM-V`, `F670Y`, `F671Y`): `nvram`, `config`, **`GPON SN`**, **`LOID/SLID`**, `MAC`.
3. **Không nạp OpenWrt lên Modem quang GPON ONT chính:** Driver quang OMCI là mã nguồn đóng; flash OpenWrt lên ONT sẽ làm mất xác thực quang với OLT nhà mạng. Giải pháp chuẩn là chuyển ONT sang **Bridge Mode** và quay PPPoE trên router OpenWrt/ImmortalWrt phía sau (ví dụ **SDMC NR3053** hoặc các dòng MediaTek Filogic / Qualcomm IPQ trong [`Doanduy09/Duydoan-IPQ-MDT`](https://github.com/Doanduy09/Duydoan-IPQ-MDT)).

---

## 📊 Ma Trận Phần Cứng & Khả Năng Hỗ Trợ (Tự Động Từ `data/devices.json`)

Cột **Bằng chứng** ghi mức chắc của thông số trên dòng đó. **DTS** nghĩa là số lấy từ file DTS đã liên kết. **Nguồn công khai** nghĩa là hồ sơ trích một trang hoặc kho cụ thể. **Ước lượng** nghĩa là khoảng, hoặc số chưa đo trên máy này — đừng flash dựa vào một ô ước lượng.

<!-- DEVICES_TABLE_START -->
| Thiết bị | Phiên bản phần cứng (Revision) | Bằng chứng | SoC / Chipset | RAM / Flash | Wi-Fi & Cổng | Trạng thái OpenWrt / Unlock | Mức rủi ro |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [**Viettel / SDMC NR3053 (AX3000)**](docs/devices/sdmc-nr3053-32x6.md) | NR3053 (Filogic 820 — 512MB/256MB) | DTS · 2026-12-20 | MediaTek MT7981B (Dual-core A53 1.3 GHz) | 512 MB DDR3L / 256 MB SPI-NAND (Dosilicon DS35Q2GBS) | AX3000 (MT7976CN: 2.4G 574 Mbps + 5G 2402 Mbps 160MHz); 1x WAN GbE + 3x LAN GbE (MT7531AE) | **OpenWrt:** Hỗ trợ xuất sắc (Duydoan-IPQ-MDT 25.12 K6.12 HNAT/WED Nhóm 05/06 & K6.18 PPE Nhóm 15/16 / KeeneticOS)<br>**Unlock:** Mở SSH/Telnet qua patch backup (nr3053-tools) hoặc U-Boot web recovery<br>**DTS:** [DTS 1](https://github.com/Doanduy09/Duydoan-IPQ-MDT/blob/master/target/linux/mediatek/dts/mt7981b-viettel-nr3053.dts) · [DTS 2](https://github.com/Doanduy09/Duydoan-IPQ-MDT/blob/master/target/linux/mediatek/dts/mt7981b-sdmc-mt3053.dts) | Thấp (Bắt buộc backup BL2/FIP/Factory; KHÔNG flash chéo ảnh 32X6) |
| [**Viettel 32X6 (vAP-32X6V1 / H32X6 AX3000)**](docs/devices/viettel-32x6.md) | vAP-32X6V1 / 32X6 (Filogic 820 — 256MB/128MB) | DTS · 2026-12-20 | MediaTek MT7981B (Dual-core A53 1.3 GHz) | 256 MB DDR3L / 128 MB SPI-NAND (Factory@0x180000, FIP@0x380000, ubi@0x580000) | AX3000 (MT7976CN: 2.4G 574 Mbps + 5G 2402 Mbps 160MHz); 1x WAN GbE + 2x LAN GbE (MT7531AE) | **OpenWrt:** Hỗ trợ tốt (Duydoan-IPQ-MDT 25.12 K6.12 HNAT/WED Nhóm 05/06 & K6.18 PPE Nhóm 15/16 U-BootMod .itb / KeeneticOS)<br>**Unlock:** Nạp U-BootMod riêng của 32X6 (KHÔNG dùng FIP/ảnh 256MB của NR3053)<br>**DTS:** [DTS 1](https://github.com/Doanduy09/Duydoan-IPQ-MDT/blob/filogic-wed-25.12/target/linux/mediatek/dts-ext/mt7981b-viettel-32x6.dts) · [DTS 2](https://github.com/Doanduy09/Duydoan-IPQ-MDT/blob/master/target/linux/mediatek/dts/mt7981b-viettel-32x6.dts) | Trung bình — Hard brick nếu flash nhầm ảnh hoặc FIP của NR3053 |
| [**Viettel vAP-120WD (Home WiFi 5)**](docs/devices/viettel-vap-120wd.md) | MT7621AT (OEM FW vAP-1.82-230928) | DTS · 2026-12-20 | MediaTek MT7621AT (Dual-core MIPS 880 MHz) | 128 MB DDR3 / 128 MB Parallel NAND (u-boot@0x0, factory@0x100000, kernel@0x140000, ubi@0x540000) | AC1200 (MT7615DN: 2.4G 300 Mbps + 5G 867 Mbps); 1x WAN GbE + 2x LAN GbE | **OpenWrt:** Hỗ trợ build trên Duydoan-IPQ-MDT Nhóm 21 master ramips-mt7621 Thuần / Không PassWall (chuẩn hóa nvmem-layout K6.18)<br>**Unlock:** Bật SSH offline bằng giải mã backup AES-256-CBC (vap120wd-openssh); nạp mới/cứu hộ Upgrade Mode~~ qua UART 57600 8N1 TFTP mục 2<br>**DTS:** [DTS 1](https://github.com/Doanduy09/Duydoan-IPQ-MDT/blob/master/target/linux/ramips/dts/mt7621_viettel_vap-120wd.dts) | Trung bình (Bắt buộc backup u-boot/config/factory; KHÔNG flash qua Web UI OEM; RAM 128MB không chạy PassWall2) |
| [**ZTE ZXHN F8705 (ONT Wi-Fi 7) & H6705 (Mesh Wi-Fi 7)**](docs/devices/zte-f8705-h6705.md) | F8705 (ONT Wi-Fi 7 XGS-PON — gói GIGA 2026) | Ước lượng · 2026-12-04 | ZTE XGS-PON Wi-Fi 7 SoC | 512 MB+ (tùy lô OEM) / 256 MB SPI-NAND (tham khảo) | Wi-Fi 7 BE3600 Dual-Band (MLO, 4096-QAM, WPA3); 1x XGS-PON + 1x LAN 2.5G + 3x LAN 1G + FXS + USB 2.0 | **OpenWrt:** Không hỗ trợ (SoC XGS-PON & OMCI đóng nguồn)<br>**Unlock:** Khuyến nghị chuyển Bridge Mode xuất PPPoE qua cổng 2.5G sang router OpenWrt | Cao nếu can thiệp flash (Giữ nguyên firmware quang OLT) |
| [**ZTE ZXHN F8705 (ONT Wi-Fi 7) & H6705 (Mesh Wi-Fi 7)**](docs/devices/zte-f8705-h6705.md) | H6705 (Node Mesh Wi-Fi 7 BE3600) | Ước lượng · 2026-12-04 | ZTE Wi-Fi 7 Mesh SoC | 512 MB (tùy lô OEM) / 128 MB - 256 MB SPI-NAND | Wi-Fi 7 BE3600 Dual-Band (MLO, WPA3); 1x 2.5G + 3x GbE + FXS + USB | **OpenWrt:** Không hỗ trợ (Chưa có DTS / driver Wi-Fi 7 đóng)<br>**Unlock:** Dùng làm Mesh Wi-Fi 7 hoặc AP/Bridge có dây 2.5G backhaul | Cao nếu can thiệp flash |
| [**SDMC NPE3036GV (ONT Quang Wi-Fi 6)**](docs/devices/sdmc-npe3036gv-vgp42x6.md#sdmc-npe3036gv) | NPE3036GV (GPON/XGS-PON AX3000) | Ước lượng · 2026-12-04 | SoC PON Wi-Fi 6 SDMC | 256 MB - 512 MB (tùy lô) / 128 MB - 256 MB | AX3000 Wi-Fi 6 (2.4G 574 Mbps + 5G 2402 Mbps, WPA3); 1x GPON/XGS-PON SC/APC + 4x LAN GbE | **OpenWrt:** Không hỗ trợ — KHÔNG flash ảnh NR3053 (khác hoàn toàn phần cứng quang)<br>**Unlock:** Khuyến nghị chuyển Bridge Mode nối sang router OpenWrt | Rất cao nếu nhầm với SDMC NR3053 |
| [**Viettel vGP-42X6V1 (ONT Quang Wi-Fi 6)**](docs/devices/sdmc-npe3036gv-vgp42x6.md#viettel-vgp-42x6v1) | vGP-42X6V1 (EasyMesh Controller cặp với vAP-32X6V1) | Nguồn công khai · 2026-12-04 | EcoNet EN7523 (Dual-core Cortex-A53, 32-bit armv7l) | 512 MiB / 128 MiB SPI-NAND | AX3000 Wi-Fi 6 Dual-Band (EasyMesh); 1x GPON SC/APC + 4x LAN GbE | **OpenWrt:** Port cộng đồng thử nghiệm Ethernet/Wi-Fi (realldz/econet-42x6-openwrt), MẤT đường quang GPON (không thuộc pipeline MTK/IPQ)<br>**Unlock:** Giữ firmware gốc chạy Bridge Mode để bảo toàn đường quang OLT | Cao nếu can thiệp flash (Mất LOID/GPON SN và mất quang GPON) |
| [**ZTE ZXHN H3601P / HV3601P / H3600 (Home WiFi 6)**](docs/devices/zte-h3601p.md) | H3601P V9 (Sanechips ZX279128S) | Nguồn công khai · 2026-12-04 | Sanechips ZX279128S (Dual-core ARM Cortex-A9 + NPU) | 256 MB - 512 MB (tùy lô) / 256 MB SPI-NAND | AX3000 Wi-Fi 6 (MT7976 / mt76); 1x WAN GbE + 2x LAN GbE | **OpenWrt:** Thử nghiệm / Port độc lập (wmemcmp/h3601p — không thuộc pipeline MTK/IPQ)<br>**Unlock:** Cần kiểm tra đúng rev V9; có tool reboot tự động & giải mã config ZTE | Cao (Nhiều biến thể phần cứng giữa các lô) |
| [**ZTE ZXHN H3601P / HV3601P / H3600 (Home WiFi 6)**](docs/devices/zte-h3601p.md) | HV3601P / H3600 & các lô OEM khác | Ước lượng · 2026-12-04 | Thay đổi theo từng lô nhà mạng (kiểm tra bootlog UART) | 256 MB / 128 MB - 256 MB SPI-NAND | AX3000 Wi-Fi 6; 1x WAN GbE + 2x LAN GbE | **OpenWrt:** Chưa có bản chung — KHÔNG flash chéo ảnh V9<br>**Unlock:** Chủ yếu chạy firmware gốc unlock/bridge AP | Rất cao nếu flash nhầm revision |
| [**ZTE ZXHN F6600P / F6601P / F6600M (ONT Wi-Fi 6)**](docs/devices/zte-f670y-h196a.md#zte-f6600p-f6601p) | F6600P / F6601P / F6600M (AX3000 GPON ONT EasyMesh) | Ước lượng · 2026-12-04 | ZTE GPON SoC Wi-Fi 6 | 256 MB - 512 MB / 128 MB - 256 MB | AX3000 Wi-Fi 6 Dual-Band (EasyMesh); 1x GPON SC/APC + 4x LAN GbE + FXS + USB | **OpenWrt:** Không hỗ trợ (Mất GPON OMCI)<br>**Unlock:** Giải mã Type 6 config, trích GPONSN/GPONPWD, mở Factory Telnet (zte-f6600p-exporter, openrouterdesk) | Cao (Không nạp OpenWrt; chuyển Bridge Mode để tối ưu) |
| [**Huawei OptiXstar HG8145X6 / X6-10 / X6-12 (ONT Wi-Fi 6)**](docs/devices/huawei-hg8145x6-v5.md#huawei-hg8145x6) | HG8145X6 / HG8145X6-10 / HG8145X6-12 | Ước lượng · 2026-12-04 | HiSilicon GPON Wi-Fi 6 SoC | 256 MB - 512 MB / 128 MB - 256 MB | AX3000 Wi-Fi 6 Dual-Band (Huawei Smart Mesh); 1x GPON SC/APC + 4x LAN GbE + FXS + USB 2.0 | **OpenWrt:** Không hỗ trợ (SoC HiSilicon GPON đóng nguồn)<br>**Unlock:** Giám sát chỉ-đọc qua Home Assistant / ontwatch; khuyến nghị Bridge Mode | Cao nếu can thiệp flash (Bảo toàn PLOAM/SN quang) |
| [**Huawei EchoLife HG8145V5 & WA8021V5 (Wi-Fi 5)**](docs/devices/huawei-hg8145x6-v5.md#huawei-hg8145v5-wa8021v5) | HG8145V5 / HG8145V5-20 (ONT GPON Wi-Fi 5) | Ước lượng · 2026-12-04 | HiSilicon Dual-core GPON SoC | 128 MB - 256 MB / 128 MB | AC1200 Wi-Fi 5 Dual-Band; 1x GPON SC/APC + 4x LAN GbE + FXS + USB | **OpenWrt:** Không hỗ trợ (ONT quang đóng nguồn)<br>**Unlock:** Chuyển Bridge Mode kết hợp router OpenWrt phía sau | Cao nếu can thiệp flash |
| [**Huawei EchoLife HG8145V5 & WA8021V5 (Wi-Fi 5)**](docs/devices/huawei-hg8145x6-v5.md#huawei-hg8145v5-wa8021v5) | WA8021V5 (Home WiFi Mesh 5 Node) | Ước lượng · 2026-12-04 | HiSilicon Mesh SoC | 128 MB (tham khảo) / 128 MB | AC1200 Wi-Fi 5 Dual-Band; Cổng Ethernet Gigabit (hỗ trợ dây backhaul) | **OpenWrt:** Không hỗ trợ (HiSilicon đóng nguồn)<br>**Unlock:** Giữ firmware gốc làm AP / Mesh phụ kéo dây | Cao nếu can thiệp flash |
| [**Viettel vG-421WD / vG-421WD-V2**](docs/devices/viettel-vg-421wd.md) | vG-421WD (FW V2803241218) & V2 | Ước lượng · 2026-12-04 | SoC GPON OEM chuyên dụng | 128 MB - 256 MB / 128 MB | AC1200 Wi-Fi 5 Dual-Band; 1x GPON SC/APC + 4x LAN GbE + USB | **OpenWrt:** Không hỗ trợ (Driver quang GPON đóng)<br>**Unlock:** Mở Root/Telnet/SSH vĩnh viễn, tắt TR-069/MQTT (unlock-421wd); hỗ trợ DDNS (V2) | Cao (Giữ nguyên phân vùng quang/GPON, khuyến nghị chuyển Bridge Mode) |
| [**Viettel / DASAN (DZS) H646GM-V, H640W / H646W / H640DW / H646EW / H660GM & W520ce**](docs/devices/dasan-h646gm-v.md) | H646GM-V (Vue Web UI) | Ước lượng · 2026-12-04 | GPON Network Processor (DZS) | 128 MB - 256 MB / 128 MB | AC1200 Wi-Fi 5 Dual-Band; 1x GPON SC/APC + 4x LAN GbE + 1x USB 2.0 | **OpenWrt:** Không hỗ trợ (ONT quang khóa OLT)<br>**Unlock:** Giám sát chỉ-đọc qua HTTPS JSON API (viettel-dasan-exporter); nên dùng Bridge Mode | Cao nếu can thiệp flash (Mất LOID/GPON SN sẽ mất kết nối OLT) |
| [**Viettel / DASAN (DZS) H646GM-V, H640W / H646W / H640DW / H646EW / H660GM & W520ce**](docs/devices/dasan-h646gm-v.md) | H640W / H646W / H640DW / H646EW / H660GM (ONT) & W520ce (Mesh Wi-Fi 5) | Ước lượng · 2026-12-04 | DASAN GPON / Mesh OEM | 128 MB / 64 MB - 128 MB | Wi-Fi 4/5 Dual-Band (tùy mã); 1x GPON + 4x LAN GbE (ONT); Ethernet GbE (W520ce) | **OpenWrt:** Không hỗ trợ<br>**Unlock:** Dùng Bridge Mode (ONT) hoặc AP phụ kéo dây (W520ce) | Cao nếu can thiệp flash |
| [**ZTE ZXHN F670Y / F671Y / F670L (ONT Wi-Fi 5)**](docs/devices/zte-f670y-h196a.md#zte-f670y-f671y) | F670Y / F671Y / F670L (AC1200 GPON ONT) | Ước lượng · 2026-12-04 | Dual-core 880 MHz (ZTE/MediaTek GPON) | 256 MB - 512 MB (tùy lô OEM) / 128 MB - 256 MB | AC1200 Wi-Fi 5 (hỗ trợ EasyMesh với H196A); 1x GPON + 4x LAN GbE | **OpenWrt:** Không hỗ trợ (Mất GPON OMCI)<br>**Unlock:** Giải mã config.bin (zte-config-utility), reboot từ xa (remote-reboot-modem-viettel) & Bridge Mode | Cao (Không ghi đè firmware OpenWrt lên ONT chính) |
| [**ZTE ZXHN H196A (Home WiFi 5)**](docs/devices/zte-f670y-h196a.md#zte-h196a) | Biến thể Realtek (RTL8197F + RTL8812BRHF) | Ước lượng · 2026-12-04 | Realtek RTL8197F | 128 MB (tham khảo) / 128 MB SPI-NAND | AC1200 Wi-Fi 5; 1x WAN GbE + 2x LAN GbE | **OpenWrt:** Rất hạn chế (Driver Realtek đóng, thiếu ổn định)<br>**Unlock:** Khuyến nghị chạy firmware gốc unlock làm AP/Mesh | Cao (Dễ brick do khác revision phần cứng) |
| [**ZTE ZXHN H196A (Home WiFi 5)**](docs/devices/zte-f670y-h196a.md#zte-h196a) | Biến thể MediaTek (MT7621 / kiểm tra thực tế bo mạch) | Ước lượng · 2026-12-04 | MediaTek (xác minh bằng UART/mở vỏ trước khi làm) | 128 MB / 128 MB | AC1200 Wi-Fi 5; 1x WAN GbE + 2x LAN GbE | **OpenWrt:** Thử nghiệm hạn chế trong cộng đồng<br>**Unlock:** Cần kiểm tra chính xác PCB & flash chip trước khi flash | Cao |
| [**ZTE ZXHN F608 / F600W (ONT GPON đời cũ)**](docs/devices/viettel-legacy-onts-and-mesh.md#zte-f608-f600w) | F608 / F600W (GPON ONT 2.4G đời cũ) | Ước lượng · 2026-12-04 | ZTE GPON SoC đời cũ | 64 MB - 128 MB / 16 MB - 64 MB | N300 Wi-Fi 4 (2.4 GHz); 1x GPON SC/APC + 4x LAN (100M/1G tùy lô) + FXS | **OpenWrt:** Không hỗ trợ (Mất GPON OMCI & bộ nhớ nhỏ)<br>**Unlock:** Giải mã config.bin (zte-config-utility); khuyến nghị Bridge Mode hoặc đổi ONT Wi-Fi 6 | Cao nếu can thiệp flash |
| [**Huawei EchoLife HG8045A5 / HG8245H / HG8245W5 (ONT GPON đời cũ)**](docs/devices/huawei-hg8145x6-v5.md#huawei-hg8045-hg8245) | HG8045A5 / HG8245H (Wi-Fi 4) & HG8245W5 (Wi-Fi 5 AC1200) | Ước lượng · 2026-12-04 | HiSilicon GPON SoC | 128 MB - 256 MB / 64 MB - 128 MB | N300 (HG8045A5/HG8245H) hoặc AC1200 Dual-Band (HG8245W5); 1x GPON SC/APC + 4x LAN (100M/1G tùy mã) + FXS + USB | **OpenWrt:** Không hỗ trợ (HiSilicon GPON đóng nguồn)<br>**Unlock:** Chuyển Bridge Mode nối sang router OpenWrt (bảo toàn PLOAM/GPON SN) | Cao nếu can thiệp flash |
| [**Nokia G-Series GPON ONT (G-240W-C / G-240W-F / G-140W-H)**](docs/devices/viettel-legacy-onts-and-mesh.md#nokia-g-series-ont) | G-240W-C / G-240W-F / G-140W-H (OLT Nokia khu vực) | Ước lượng · 2026-12-04 | Nokia / Broadcom / Realtek GPON SoC (tùy lô) | 128 MB - 256 MB / 128 MB | AC1200 Wi-Fi 5 Dual-Band; 1x GPON SC/APC + 4x LAN GbE + FXS + USB | **OpenWrt:** Không hỗ trợ (Stack GPON OMCI Nokia đóng hoàn toàn)<br>**Unlock:** Chuyển Bridge Mode đẩy PPPoE sang router OpenWrt phía sau | Cao nếu can thiệp flash |
| [**TP-Link Aginet HX220 / HX510 / EX220 (Mesh & Router Wi-Fi 6)**](docs/devices/viettel-legacy-onts-and-mesh.md#tplink-hx220-hx510-ex220) | HX220 (AX1800 Mesh) & HX510 (AX3000 Mesh) | Ước lượng · 2026-12-04 | MediaTek / Broadcom ISP Aginet (tùy lô) | 256 MB / 128 MB (khóa chữ ký Aginet) | AX1800 / AX3000 Wi-Fi 6 Dual-Band (EasyMesh); 3x GbE (HX220/HX510) | **OpenWrt:** Chưa hỗ trợ (Firmware Aginet EasyMesh đóng)<br>**Unlock:** Dùng làm AP / Mesh có dây sau router chính OpenWrt | Cao nếu can thiệp flash |
| [**TP-Link Aginet HX220 / HX510 / EX220 (Mesh & Router Wi-Fi 6)**](docs/devices/viettel-legacy-onts-and-mesh.md#tplink-hx220-hx510-ex220) | EX220 v1 / v2 (Bản VN phổ biến 16MB SPI-NOR) | Ước lượng · 2026-12-04 | MediaTek MT7621AT + MT7915D | 128 MB - 256 MB / 16 MB SPI-NOR (KHÁC hoàn toàn bản RU MTS 128MB NAND) | AX1800 Wi-Fi 6 Dual-Band; 1x WAN GbE + 4x LAN GbE | **OpenWrt:** Bản 16MB SPI-NOR không đủ flash cho bộ DoanDuy đầy đủ (KHÔNG flash chéo ảnh ex220-v1-nand)<br>**Unlock:** Dùng firmware gốc làm AP hoặc tự build OpenWrt tối giản cho đúng mã SPI-NOR | Rất cao nếu nhầm giữa SPI-NOR 16MB và RU NAND 128MB |
<!-- DEVICES_TABLE_END -->

---

## Bản build đã gắn profile

Chỉ những profile mà hồ sơ thiết bị hoặc trang release đã nêu (tìm kiếm nhanh tất cả phiên bản & mã SHA-256 trên [Duydoan Firmware Finder](https://doanduy09.github.io/Duydoan-IPQ-MDT/) hoặc trang [GitHub Releases](https://github.com/Doanduy09/Duydoan-IPQ-MDT/releases)). Ô checksum ghi `chưa gắn trong hub` khi kho này không lưu `sha256` — đối chiếu file checksum trên nhánh hoặc trang release trước khi nạp. Không flash chéo profile giữa NR3053, 32X6 và vAP-120WD.

<!-- BUILDS_TABLE_START -->
| Thiết bị | Bản build | Profile | Artifact | Ref | Checksum |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [Viettel / SDMC NR3053 (AX3000)](docs/devices/sdmc-nr3053-32x6.md) | [Nhóm 05 · ImmortalWrt 25.12 mt_wifi HNAT/WED U-BootMod (Thuần / No-PassWall)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=NR3053) | `viettel_nr3053` | `squashfs-sysupgrade.itb` | `filogic-wed-25.12` | chưa gắn trong hub |
| [Viettel / SDMC NR3053 (AX3000)](docs/devices/sdmc-nr3053-32x6.md) | [Nhóm 06 · ImmortalWrt 25.12 mt_wifi HNAT/WED U-BootMod (PassWall 2)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=NR3053) | `viettel_nr3053` | `squashfs-sysupgrade.itb` | `filogic-wed-25.12` | chưa gắn trong hub |
| [Viettel / SDMC NR3053 (AX3000)](docs/devices/sdmc-nr3053-32x6.md) | [Nhóm 05/06 · ImmortalWrt 25.12 HNAT/WED Stock U-Boot (factory.ubi chỉ có ở bản Thuần)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=NR3053) | `sdmc_mt3053` | `factory.ubi (Thuần) / squashfs-sysupgrade.bin` | `filogic-wed-25.12` | chưa gắn trong hub |
| [Viettel / SDMC NR3053 (AX3000)](docs/devices/sdmc-nr3053-32x6.md) | [Nhóm 15 · ImmortalWrt SNAPSHOT K6.18 PPE U-BootMod (Thuần / No-PassWall)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=NR3053) | `viettel_nr3053` | `squashfs-sysupgrade.itb` | `master` | chưa gắn trong hub |
| [Viettel / SDMC NR3053 (AX3000)](docs/devices/sdmc-nr3053-32x6.md) | [Nhóm 16 · ImmortalWrt SNAPSHOT K6.18 PPE U-BootMod (PassWall 2)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=NR3053) | `viettel_nr3053` | `squashfs-sysupgrade.itb` | `master-passwall` | chưa gắn trong hub |
| [Viettel / SDMC NR3053 (AX3000)](docs/devices/sdmc-nr3053-32x6.md) | [Nhóm 15/16 · ImmortalWrt SNAPSHOT K6.18 Stock U-Boot (factory.ubi chỉ có ở bản Thuần)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=NR3053) | `sdmc_mt3053` | `factory.ubi (Thuần) / squashfs-sysupgrade.bin` | `master` | chưa gắn trong hub |
| [Viettel / SDMC NR3053 (AX3000)](docs/devices/sdmc-nr3053-32x6.md) | [ImmortalWrt 25.12.2](https://github.com/diepkhoa/sdmc-nr3053-repo/releases/tag/v25.12.2) | `sdmc_nr3053` | `squashfs-sysupgrade.bin` | `v25.12.2` | chưa gắn trong hub |
| [Viettel 32X6 (vAP-32X6V1 / H32X6 AX3000)](docs/devices/viettel-32x6.md) | [Nhóm 05 · ImmortalWrt 25.12 mt_wifi HNAT/WED U-BootMod (Thuần / No-PassWall)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=32X6) | `viettel_32x6` | `squashfs-sysupgrade.itb` | `filogic-wed-25.12` | chưa gắn trong hub |
| [Viettel 32X6 (vAP-32X6V1 / H32X6 AX3000)](docs/devices/viettel-32x6.md) | [Nhóm 06 · ImmortalWrt 25.12 mt_wifi HNAT/WED U-BootMod (PassWall 2)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=32X6) | `viettel_32x6` | `squashfs-sysupgrade.itb` | `filogic-wed-25.12` | chưa gắn trong hub |
| [Viettel 32X6 (vAP-32X6V1 / H32X6 AX3000)](docs/devices/viettel-32x6.md) | [Nhóm 15 · ImmortalWrt SNAPSHOT K6.18 mt76 PPE U-BootMod (Thuần / No-PassWall)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=32X6) | `viettel_32x6` | `squashfs-sysupgrade.itb` | `master` | chưa gắn trong hub |
| [Viettel 32X6 (vAP-32X6V1 / H32X6 AX3000)](docs/devices/viettel-32x6.md) | [Nhóm 16 · ImmortalWrt SNAPSHOT K6.18 mt76 PPE U-BootMod (PassWall 2)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=32X6) | `viettel_32x6` | `squashfs-sysupgrade.itb` | `master-passwall` | chưa gắn trong hub |
| [Viettel vAP-120WD (Home WiFi 5)](docs/devices/viettel-vap-120wd.md) | [Nhóm 21 · ImmortalWrt SNAPSHOT K6.18 Thuần / No-PassWall (Nạp mới / Cứu hộ UART TFTP mục 2)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=vAP-120WD) | `viettel_vap-120wd` | `squashfs-factory.bin` | `master` | chưa gắn trong hub |
| [Viettel vAP-120WD (Home WiFi 5)](docs/devices/viettel-vap-120wd.md) | [Nhóm 21 · ImmortalWrt SNAPSHOT K6.18 Thuần / No-PassWall (Nâng cấp từ OpenWrt)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=vAP-120WD) | `viettel_vap-120wd` | `squashfs-sysupgrade.bin` | `master` | chưa gắn trong hub |
<!-- BUILDS_TABLE_END -->

---

## 📚 Danh Mục Kho GitHub Đã Xác Thực (Tự Động Từ `data/repos.json`)

<!-- REPOS_TABLE_START -->
### 1. Firmware OpenWrt / ImmortalWrt / KeeneticOS & Bản dựng CI

| Kho lưu trữ | Dòng máy hỗ trợ | Sao / Fork | Ngôn ngữ | Cập nhật | Mô tả kỹ thuật |
| :--- | :--- | :-: | :--- | :--- | :--- |
| [`Doanduy09/Duydoan-IPQ-MDT`](https://github.com/Doanduy09/Duydoan-IPQ-MDT) | SDMC NR3053, Viettel 32X6, Viettel vAP-120WD, ZBT-WG3526 (16M/32M), Xiaomi 3G / 3 Pro, ZTE ONT ZWRT (39 máy ZX279133/ZX279132) | 13 / 7 | C | 2026-12-31 | Hệ thống CI 33 nhóm ROM tự động (ImmortalWrt 25.12 K6.12 mt_wifi HNAT/WED & Qualcomm Full-NSS, SNAPSHOT K6.18 PPE/Airoha/Rockchip, và nhánh zte-zwrt K7.3 NPU/PON cho 39 mã ZTE ONT ZX279133/ZX279132 từ fxfall/ZWRT, tách biệt bản Thuần vs PassWall 2) — tìm ROM & tùy chọn LuCI trực tiếp tại https://doanduy09.github.io/Duydoan-IPQ-MDT/. |
| [`Doanduy09/luci-app-doanduy-modem`](https://github.com/Doanduy09/luci-app-doanduy-modem) | SDMC NR3053, Viettel 32X6, Viettel vAP-120WD, OpenWrt / ImmortalWrt 25.12 & K6.18 | 0 / 0 | Shell | 2026-12-31 | Bộ ứng dụng LuCI DOANDUY 5G/LTE Modem Suite (v2.9.0+): quay số QMI/MBIM/XMM/ECM (L860-GL, FM350-GL, EM9190, RM520N), gộp băng thông Multi-WAN Bonding, Auto-Mesh Đa Chip, SmartHome & cập nhật OTA kênh đôi cho OpenWrt/ImmortalWrt. |
| [`fxfall/ZWRT`](https://github.com/fxfall/ZWRT) | ZTE ZX279133 / ZX279132 ONT (F7005/F7015/F7615/G7615/G7715/SR1010/SR7420 — tham khảo dòng ZTE XGS-PON; chưa có F8705) | 991 / 504 | C | 2026-12-31 | Kho cộng đồng lớn nhất port ImmortalWrt Kernel 7.3 cho 39 mã ONT/Router ZTE ZX279133 & ZX279132 (NPU offload, PON, Smart SQM, Wi-Fi 6/7); đã tích hợp build CI tự động trong Doanduy09/Duydoan-IPQ-MDT (nhánh zte-zwrt). Chưa có DTS cho ZTE F8705. |
| [`realldz/econet-42x6-openwrt`](https://github.com/realldz/econet-42x6-openwrt) | Viettel vGP-42X6V1 | 11 / 5 | Shell | 2026-12-24 | Port OpenWrt cộng đồng cho ONT Econet vGP-42X6V1 (Airoha EN7523): DTS, patch kernel và Image Builder. Ethernet/Wi-Fi thử nghiệm; đường quang GPON không hoạt động. |
| [`diepkhoa/sdmc-nr3053-repo`](https://github.com/diepkhoa/sdmc-nr3053-repo) | SDMC NR3053 | 8 / 3 | N/A | 2026-12-28 | Build ImmortalWrt 25.12.x tự động hàng tuần, ổn định, không cá nhân hóa, hỗ trợ U-Boot web recovery (uboot-ubi-httpd), bảo toàn 1 WAN + 3 LAN & MAC gốc. |
| [`wmemcmp/h3601p`](https://github.com/wmemcmp/h3601p) | ZTE ZXHN H3601P V9 | 5 / 0 | N/A | 2026-10-11 | Port OpenWrt độc lập, phân tích dump và tài liệu phần cứng chi tiết cho ZTE H3601P V9 (Sanechips ZX279128S, NPU, mt76 Wi-Fi 6). |
| [`linhsayshii/keeneticos-nr3053`](https://github.com/linhsayshii/keeneticos-nr3053) | SDMC NR3053 | 3 / 5 | Python | 2026-10-20 | Port KeeneticOS (KN-3811) cho Viettel NR3053 (MT7981B, Dosilicon DS35Q2GBS SPI-NAND) kèm patch kernel, U-Boot, BL2 và script build. |
| [`kickats/nr3053-openwrt-ci-voz`](https://github.com/kickats/nr3053-openwrt-ci-voz) | SDMC NR3053 | 2 / 2 | CSS | 2026-12-07 | Kho CI biên dịch OpenWrt cho SDMC NR3053 của cộng đồng VOZ. |
| [`duyhien94k/Immortalwrt-SDMC-NR3053`](https://github.com/duyhien94k/Immortalwrt-SDMC-NR3053) | SDMC NR3053 | 0 / 0 | N/A | 2026-12-28 | Kho biên dịch ImmortalWrt chuyên biệt cho Viettel SDMC NR3053 cập nhật thường xuyên. |
| [`kreier/nr3053`](https://github.com/kreier/nr3053) | SDMC NR3053 | 0 / 0 | HTML | 2026-12-27 | Tài liệu song ngữ Anh/Việt mổ xẻ phần cứng NR3053, bảng phân vùng MTD gốc (mtd0-mtd11), hướng dẫn flash/recovery OpenWrt 24.10, ImmortalWrt 25.12 và KeeneticOS. |
| [`ntd190502/nr3053-immortalwrt-clean`](https://github.com/ntd190502/nr3053-immortalwrt-clean) | SDMC NR3053 | 0 / 0 | N/A | 2026-12-02 | Bản dựng ImmortalWrt 25.12 sạch (Kernel 6.12 + MTK SDK + Aurora + USB3 + 10MB RAM Log) cho Viettel NR3053. |
| [`capt4780/wiflow-fw-nr3053`](https://github.com/capt4780/wiflow-fw-nr3053) | SDMC NR3053 | 0 / 0 | Shell | 2026-12-01 | Bản firmware WiFlow tùy biến xây dựng riêng cho phần cứng SDMC NR3053. |
| [`diepkhoa/sdmc-nr3053-kmods`](https://github.com/diepkhoa/sdmc-nr3053-kmods) | SDMC NR3053 | 0 / 0 | N/A | 2026-11-26 | Kho gói kernel module (kmods) đồng bộ trực tiếp với bản dựng diepkhoa/sdmc-nr3053-repo. |
| [`thanhnhu/keenetic-32x6`](https://github.com/thanhnhu/keenetic-32x6) | Viettel 32X6 | 0 / 1 | Python | 2026-11-24 | Port và script biên dịch KeeneticOS dành cho router Viettel 32X6 (MediaTek MT7981B, 256MB RAM / 128MB SPI-NAND). |
| [`TruongPhu027/nr3053-build`](https://github.com/TruongPhu027/nr3053-build) | SDMC NR3053 | 0 / 0 | Shell | 2026-11-11 | Bản dựng ImmortalWrt cho Viettel NR3053 hỗ trợ mod phần cứng cổng USB, quạt tản nhiệt và I2C. |
| [`cuongpipe/120wd`](https://github.com/cuongpipe/120wd) | Viettel vAP-120WD | 0 / 0 | N/A | 2026-10-13 | Thông số phần cứng, DTS (mt7621_viettel_vap-120wd), bản đồ MTD, ảnh OpenWrt và hướng dẫn nạp qua UART TFTP cho Viettel vAP-120WD. |
| [`TiepPham0812/nr3053-fw`](https://github.com/TiepPham0812/nr3053-fw) | SDMC NR3053 | 0 / 0 | Shell | 2026-10-07 | Firmware ImmortalWrt biên dịch cho SDMC NR3053 có kích hoạt hỗ trợ mod USB. |
| [`CloudHoang/immortalwrt-mt798x-rebase`](https://github.com/CloudHoang/immortalwrt-mt798x-rebase) | SDMC NR3053, Viettel 32X6 | 0 / 0 | C | 2026-09-21 | Bản dựng ImmortalWrt 25.12 (sysupgrade.itb & initramfs-recovery.itb) đã kiểm thử cho Viettel 32X6 và SDMC NR3053. |
| [`manhhaikd-dell/immortalwrt-Viettel-32x6-NEW`](https://github.com/manhhaikd-dell/immortalwrt-Viettel-32x6-NEW) | Viettel 32X6 | 0 / 0 | C | 2026-07-23 | Mã nguồn và cấu hình biên dịch ImmortalWrt dành riêng cho router Viettel 32X6. |
| [`Lynx1032/nr3053_backup-openwrt`](https://github.com/Lynx1032/nr3053_backup-openwrt) | SDMC NR3053 | 0 / 0 | N/A | 2026-04-05 | Lưu trữ cấu hình và bản dựng OpenWrt giữ nguyên layout phân vùng gốc của Viettel SDMC NR3053. |

### 2. Công cụ Unlock, Mở SSH/Telnet, Root & Giải mã Config

| Kho lưu trữ | Dòng máy hỗ trợ | Sao / Fork | Ngôn ngữ | Cập nhật | Mô tả kỹ thuật |
| :--- | :--- | :-: | :--- | :--- | :--- |
| [`mkst/zte-config-utility`](https://github.com/mkst/zte-config-utility) | ZTE ZXHN F670Y / F671Y / F670L, ZTE ZXHN H196A / H3601P | 542 / 146 | Python | 2026-10-23 | Bộ công cụ Python chuẩn cộng đồng giải mã/mã hóa file backup config.bin cho nhiều dòng router & GPON ONT ZTE ZXHN. |
| [`vevsvevs/zte-f6600p-exporter`](https://github.com/vevsvevs/zte-f6600p-exporter) | ZTE ZXHN F6600P (tham khảo ZTE) | 6 / 1 | Python | 2026-11-22 | Giải mã cấu hình Type 6 của ZTE F6600P, trích xuất thông số quang (GPONSN, GPONPWD), mở Factory Telnet tạm thời và đóng gói lại XML. |
| [`Tiendepchai/vap120wd-openssh`](https://github.com/Tiendepchai/vap120wd-openssh) | Viettel vAP-120WD | 5 / 6 | JavaScript | 2026-11-24 | Công cụ offline giải mã file backup AES-256-CBC (OEM vAP-1.82-230928), kiểm tra MD5, patch bật SSH và mã hóa lại để nạp vào router vAP-120WD. |
| [`quytttb/nr3053-tools`](https://github.com/quytttb/nr3053-tools) | SDMC NR3053 | 3 / 2 | Python | 2026-08-10 | Bộ tiện ích host-side Python: unlock_nr3053.py (patch backup mở SSH/Telnet) và patch_factory_throughwall.py (tinh chỉnh phân vùng Factory tăng công suất Wi-Fi xuyên tường). |
| [`EHVNArchive/unlock-421wd`](https://github.com/EHVNArchive/unlock-421wd) *(Archived)* | Viettel vG-421WD | 0 / 0 | JavaScript | 2026-06-28 | Script mở Root shell, kích hoạt Telnet/SSH vĩnh viễn và vô hiệu hóa TR-069 (CWMP) / TMSClient (MQTT) trên GPON ONT Viettel vG-421WD (FW V2803241218). |

### 3. Giám sát (Monitoring), DDNS, Reboot & Tự động hóa

| Kho lưu trữ | Dòng máy hỗ trợ | Sao / Fork | Ngôn ngữ | Cập nhật | Mô tả kỹ thuật |
| :--- | :--- | :-: | :--- | :--- | :--- |
| [`Scydact/homeassistant-huawei-ont`](https://github.com/Scydact/homeassistant-huawei-ont) | Huawei HG8145X6-10 | 3 / 0 | N/A | 2025-07-13 | Tích hợp Home Assistant theo dõi thông số vận hành chỉ-đọc cho GPON ONT Huawei OptiXstar HG8145X6-10 và các dòng tương đương. |
| [`longlong7211/AutoUpdateDNS`](https://github.com/longlong7211/AutoUpdateDNS) | Viettel ONT | 1 / 0 | JavaScript | 2024-08-10 | Script Node.js đăng nhập modem ONT Viettel để lấy IP WAN công cộng và tự động cập nhật bản ghi Cloudflare DNS. |
| [`msartawi/openrouterdesk`](https://github.com/msartawi/openrouterdesk) | ZTE ZXHN F6600P | 0 / 0 | TypeScript | 2026-12-24 | Ứng dụng Windows local-first quản lý chỉ-đọc an toàn theo kiến trúc adapter, hỗ trợ đầu tiên cho ZTE F6600P. |
| [`binhnlt/viettel-dasan-exporter`](https://github.com/binhnlt/viettel-dasan-exporter) | DASAN / DZS H646GM-V | 0 / 0 | Python | 2026-11-13 | Prometheus exporter chỉ-đọc qua HTTPS JSON API cho Viettel H646GM-V: thu thập công suất quang Rx/Tx, nhiệt độ module quang, lưu lượng WAN/LAN/Wi-Fi và danh sách DHCP. |
| [`thuan2802826/router-ip-changer`](https://github.com/thuan2802826/router-ip-changer) | Router Viettel | 0 / 0 | N/A | 2026-11-08 | Ứng dụng Android đổi IP WAN router Viettel nhanh chỉ với 1 chạm. |
| [`EnochT14/ontwatch`](https://github.com/EnochT14/ontwatch) | Huawei HG8145X6 | 0 / 0 | HTML | 2026-08-13 | Dashboard tự host theo dõi tín hiệu quang, WAN/PPPoE, lưu lượng theo SSID và log sự kiện cho Huawei HG8145X6 GPON ONT. |
| [`2movn/Router-Manager`](https://github.com/2movn/Router-Manager) | Router Viettel / FPT / VNPT | 0 / 0 | N/A | 2026-06-18 | Công cụ quản lý xoay IP và tạo proxy dân cư hỗ trợ các dòng router nhà mạng Viettel, FPT, VNPT. |
| [`KotVnn/custom-ddns-vg-421wd-v2`](https://github.com/KotVnn/custom-ddns-vg-421wd-v2) | Viettel vG-421WD-V2 | 0 / 0 | JavaScript | 2026-03-02 | Ứng dụng Node.js / Docker theo dõi messages.log mỗi 3 giây qua HTTPS trên vG-421WD-V2 để phát hiện đổi IP PPP và cập nhật Cloudflare DDNS. |
| [`vulieumang/remote-reboot-modem-viettel`](https://github.com/vulieumang/remote-reboot-modem-viettel) | ZTE F670Y, ZTE F671Y | 0 / 0 | HTML | 2025-12-30 | Công cụ khởi động lại modem Viettel (F670Y, F671Y và dòng tương đương) 1-click hỗ trợ Chrome Extension, Node.js và PHP. |
| [`byGOG/ZTE-H3601P`](https://github.com/byGOG/ZTE-H3601P) *(Nguồn tạm ẩn/404)* | ZTE ZXHN H3601P | 0 / 0 | Python | 2025-06-30 | Script Python tự động khởi động lại ZTE H3601P và kiểm tra trạng thái thay đổi IP WAN. |
| [`ShindouAris/portForwarding-auto-change--Viettel-router-only-`](https://github.com/ShindouAris/portForwarding-auto-change--Viettel-router-only-) | Viettel ONT (Web UI) | 0 / 0 | Python | 2024-04-06 | Script Selenium tự động cập nhật rule Port Forwarding trên giao diện web router Viettel. |
<!-- REPOS_TABLE_END -->

---

## 🗂️ Cấu Trúc Kho & Quy Trình Tự Động Hóa

```text
viettel-router-hub/
├── data/
│   ├── devices.json           # SSOT thông số thiết bị theo từng hardware revision
│   └── repos.json             # SSOT danh mục repo GitHub đã xác thực
├── docs/
│   ├── SAFETY.md              # Quy tắc an toàn backup MTD, bảo vệ GPON & DMCA
│   └── devices/               # Hồ sơ kỹ thuật chuyên sâu từng dòng máy
├── CONTRIBUTING.md            # Cách sửa revision, mức bằng chứng và device id
├── scripts/
│   ├── catalog.py             # Validate JSON (--check) & render bảng README (--render)
│   └── sync_github_stats.py   # Đồng bộ stars/forks/pushed_at bằng 1 request GraphQL
├── tests/
│   └── test_catalog_lab.py    # Bộ test tự động (positive + edge cases + mock GraphQL)
└── .github/workflows/
    ├── ci-validate.yml        # Kiểm định schema, đồng bộ README & chạy test khi push/PR
    └── sync-stats.yml         # Đồng bộ dữ liệu GitHub hàng tuần / chạy tay an toàn
```

### Lệnh thao tác cục bộ

```bash
# 1. Kiểm định dữ liệu JSON & trạng thái đồng bộ README
python3 scripts/catalog.py --check

# 2. Cập nhật lại bảng trong README.md sau khi sửa data/*.json
python3 scripts/catalog.py --render

# 3. Đồng bộ lại stars/forks/pushed_at từ GitHub (yêu cầu biến môi trường GITHUB_TOKEN)
python3 scripts/sync_github_stats.py && python3 scripts/catalog.py --render

# 4. Chạy bộ kiểm thử Lab
python3 -m unittest discover -s tests -v
```
