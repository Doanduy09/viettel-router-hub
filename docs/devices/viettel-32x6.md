# Hồ Sơ Kỹ Thuật: Viettel 32X6 (`vAP-32X6V1` / `H32X6` — AX3000)

> [!CAUTION]
> **KHÔNG ĐƯỢC FLASH CHÉO ẢNH HOẶC FIP CỦA SDMC NR3053 SANG VIETTEL 32X6!**
> Tuy dùng chung SoC `MT7981B`, **Viettel 32X6 chỉ có 256 MB RAM / 128 MB SPI-NAND / 1 WAN + 2 LAN** và offset `Factory` ở `0x180000`, `FIP` ở `0x380000`, `ubi` ở `0x580000`. Trong khi đó **NR3053 là 512 MB RAM / 256 MB SPI-NAND / 1 WAN + 3 LAN** (`Factory@0x200000`, `FIP@0x400000`, `ubi@0x600000`). Nạp nhầm sẽ gây **hard brick**.

## 1. Thông số phần cứng xác thực từ DTS

Đối chiếu trực tiếp [`mt7981b-viettel-32x6.dts`](https://github.com/Doanduy09/Duydoan-IPQ-MDT/blob/filogic-wed-25.12/target/linux/mediatek/dts-ext/mt7981b-viettel-32x6.dts):

- **SoC:** MediaTek **MT7981B** (Filogic 820, Dual-core ARM Cortex-A53 1.3 GHz)
- **RAM:** **256 MB DDR3L** (`reg = <0x0 0x40000000 0x0 0x10000000>`)
- **Flash:** **128 MB SPI-NAND** (`ubi` kết thúc tại `0x8000000`)
- **Wi-Fi:** AX3000 (`MT7976CN`: 2.4 GHz 574 Mbps + 5 GHz 2402 Mbps, 160 MHz)
- **Cổng mạng:** **1x WAN GbE + 2x LAN GbE** (`MT7531AE`: `port@0=wan`, `port@1=lan1`, `port@2=lan2`)
- **Nút bấm & LED:** `mesh` (GPIO 0), `reset` (GPIO 1); LED RGB trạng thái (`red`=GPIO 5, `blue`=GPIO 7, `green`=GPIO 8)

## 2. Bản đồ phân vùng SPI-NAND (Layout U-BootMod OpenWrt/ImmortalWrt)

| Phân vùng | Địa chỉ bắt đầu | Kích thước | Ghi chú |
| :--- | :--- | :--- | :--- |
| `BL2` | `0x000000` | `0x100000` (1 MiB) | Read-only — **Bắt buộc backup** |
| `u-boot-env` | `0x100000` | `0x080000` (512 KiB) | Read-only |
| `Factory` | `0x180000` | `0x200000` (2 MiB) | EEPROM RF (`0x0..0x1000`) & MAC (`0x24`, `0x2a`) — **Bắt buộc backup** |
| `FIP` | `0x380000` | `0x200000` (2 MiB) | BL31 + U-Boot — **Bắt buộc backup** |
| `ubi` | `0x580000` | `0x7a80000` (~122.5 MiB) | Chứa volume `fit`, `ubootenv`, `ubootenv2` |

## 3. Firmware & Kho mã nguồn hỗ trợ

- **ImmortalWrt 25.12 (`mt_wifi` + Hardware HNAT/WED — Nhóm `05` Thuần & Nhóm `06` PassWall 2):** Tải trực tiếp tại **[Duydoan Firmware Finder (`?q=32X6`)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=32X6)** (nhánh `filogic-wed-25.12`, profile `viettel_32x6` — xuất ảnh `squashfs-sysupgrade.itb` cho máy đã cài U-BootMod; `ci-prepare.sh` lược bỏ `preloader.bin`/`bl31-uboot.fip`, cần lấy bộ nạp bootloader lần đầu từ các kho cộng đồng 32X6 bên dưới).
- **ImmortalWrt SNAPSHOT Kernel 6.18 (`mt76` + PPE HNAT/WED — Nhóm `15` Thuần & Nhóm `16` PassWall 2):** Tải tại **[`?q=32X6`](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=32X6)** (nhánh `master` & `master-passwall`, profile `viettel_32x6` — nạp `squashfs-sysupgrade.itb` sau khi đã chuyển sang U-BootMod).
- **Cộng đồng ImmortalWrt / KeeneticOS cho 32X6:** [`CloudHoang/immortalwrt-mt798x-rebase`](https://github.com/CloudHoang/immortalwrt-mt798x-rebase), [`manhhaikd-dell/immortalwrt-Viettel-32x6-NEW`](https://github.com/manhhaikd-dell/immortalwrt-Viettel-32x6-NEW), [`thanhnhu/keenetic-32x6`](https://github.com/thanhnhu/keenetic-32x6).

## 4. Lưu ý vận hành an toàn

- Do máy chỉ có **256 MB RAM**, ưu tiên dùng bản **Không PassWall** hoặc cấu hình rule-set gọn nhẹ nếu chạy `PassWall2` (`sing-box`).
- Luôn kiểm tra đúng tên file chứa `viettel_32x6` và định dạng `.itb` trước khi sysupgrade.
