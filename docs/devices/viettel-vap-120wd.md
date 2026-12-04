# Hồ Sơ Kỹ Thuật: Viettel vAP-120WD (Home WiFi 5 AC1200)

## 1. Thông số phần cứng xác thực

Dựa trên phân tích DTS & OpenWrt upstream PR đang mở (chưa merge) [`openwrt/openwrt#16610`](https://github.com/openwrt/openwrt/pull/16610) cùng dump MTD từ cộng đồng ([`cuongpipe/120wd`](https://github.com/cuongpipe/120wd)):

- **SoC:** MediaTek **MT7621AT** (Dual-core MIPS 880 MHz, `ramips/mt7621`)
- **RAM:** **128 MB DDR3**
- **Flash:** **128 MB Parallel NAND** (`IMAGE_SIZE := 121600k`)
- **Wi-Fi:** MediaTek **MT7615DN** (Dual-band AC1200: 2.4 GHz 300 Mbps + 5 GHz 867 Mbps)
- **Cổng kết nối:** 1x WAN Gigabit + 2x LAN Gigabit (`port@2=wan`, `port@3=lan1`, `port@4=lan2`)
- **Firmware OEM phổ biến:** `vAP-1.82-230928`

### Bản đồ phân vùng MTD (Tổng hợp OpenWrt PR `#16610` & dump `cuongpipe/120wd`)

| Phân vùng | Địa chỉ bắt đầu | Kích thước | Ghi chú |
| :--- | :--- | :--- | :--- |
| `u-boot` (`0x0`, 512 KiB) & `config` (`0x80000`, 512 KiB) | `0x000000` | `0x100000` (1 MiB) | Read-only (xác minh từ dump `cuongpipe/120wd`) — **Bắt buộc backup** |
| `factory` | `0x100000` | `0x040000` (256 KiB) | EEPROM Wi-Fi MT7615DN & MAC (`0x4`, `0xe000`, `0xe006`) — **Bắt buộc backup** |
| `kernel` | `0x140000` | `0x400000` (4 MiB) | Kernel LZMA uImage |
| `ubi` | `0x540000` | `0x72c0000` (~114.75 MiB) | RootFS SquashFS + Overlay |

## 2. Mở SSH không cần hàn UART (Khuyến nghị)

1. Xuất file sao lưu cấu hình (backup) từ giao diện quản trị web của `vAP-120WD`.
2. Sử dụng công cụ Python offline [`Tiendepchai/vap120wd-openssh`](https://github.com/Tiendepchai/vap120wd-openssh) (`vap120wd_backup_ssh_clone.py`):
   - Giải mã file backup `AES-256-CBC` và kiểm tra mã băm `MD5`.
   - Patch cấu hình trong gói TAR để kích hoạt dịch vụ SSH.
   - Mã hóa lại file backup và upload ngược lên router qua Web UI.

## 3. Chuyển sang OpenWrt / ImmortalWrt

- **Bản build tự động hàng đêm (DOANDUY):** [`Doanduy09/Duydoan-IPQ-MTK`](https://github.com/Doanduy09/Duydoan-IPQ-MTK) — nhánh `master` (Kernel 6.18, target `ramips-mt7621`, profile `viettel_vap-120wd`, **bản Không PassWall** để tránh OOM trên RAM 128 MB).
- **Nguồn DTS chuẩn:** [`mt7621_viettel_vap-120wd.dts`](https://github.com/Doanduy09/Duydoan-IPQ-MTK/blob/master/target/linux/ramips/dts/mt7621_viettel_vap-120wd.dts) (chuyển sang chuẩn Kernel 6.18 `nvmem-layout` dựa trên PR chưa merge [`openwrt/openwrt#16610`](https://github.com/openwrt/openwrt/pull/16610) & [`cuongpipe/120wd`](https://github.com/cuongpipe/120wd)).
- **Nạp lần đầu:** Chuẩn bị ảnh cài đặt `*-viettel_vap-120wd-squashfs-factory.bin` *(KHÔNG nhầm với file backup phân vùng hiệu chuẩn `factory`)* + TFTP server, kết nối UART (57600 8N1), bấm `2` vào chế độ nạp firmware bootloader → nhập `y` và địa chỉ TFTP.
- **Bắt buộc backup** trước khi ghi đè: phân vùng `u-boot`, `config` và `factory` (hiệu chuẩn sóng Wi-Fi MT7615DN & MAC gốc).
