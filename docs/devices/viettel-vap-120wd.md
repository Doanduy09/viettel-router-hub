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

## 3. Chuyển sang OpenWrt / ImmortalWrt (Nhóm 21 trên `Duydoan-IPQ-MDT`)

- **Bản build tự động hàng đêm (DOANDUY — Nhóm 21 `ramips/mt7621` Thuần / Không PassWall):** Tải trực tiếp tại **[Duydoan Firmware Finder (`?q=vAP-120WD`)](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=vAP-120WD)** — nhánh `master` (Kernel 6.18, target `ramips-mt7621`, profile `viettel_vap-120wd`). Thiết bị được cố ý loại khỏi Nhóm 22 (`master-passwall`) để tránh tràn bộ nhớ (OOM) trên RAM 128 MB.
  - **Ảnh nạp lần đầu từ U-Boot (`TFTP Option 2`):** `*-ramips-mt7621-viettel_vap-120wd-squashfs-factory.bin` *(KHÔNG nhầm với file backup phân vùng hiệu chuẩn MTD `factory` tại `0x100000`)*.
  - **Ảnh nâng cấp khi đã chạy OpenWrt/ImmortalWrt:** `*-ramips-mt7621-viettel_vap-120wd-squashfs-sysupgrade.bin` *(chỉ dùng qua LuCI hoặc lệnh `sysupgrade`, tuyệt đối KHÔNG nạp file `sysupgrade.bin` trong U-Boot TFTP)*.
- **Nguồn DTS chuẩn Kernel 6.18:** [`mt7621_viettel_vap-120wd.dts`](https://github.com/Doanduy09/Duydoan-IPQ-MDT/blob/master/target/linux/ramips/dts/mt7621_viettel_vap-120wd.dts) (đã chuẩn hóa `nvmem-layout` và `compatible = "linux,ubi"`, khắc phục các điểm chưa hoàn thiện trên PR upstream chưa merge [`openwrt/openwrt#16610`](https://github.com/openwrt/openwrt/pull/16610) & [`cuongpipe/120wd`](https://github.com/cuongpipe/120wd)).
- **Cảnh báo chống Brick:**
  - **TUYỆT ĐỐI KHÔNG** upload trực tiếp ảnh OpenWrt (kể cả bản tự build từ PR `openwrt#16610`) qua trang **Web UI Upgrade Firmware** của firmware gốc Viettel OEM (`vAP-1.82-230928`). Trình nâng cấp OEM dùng layout Dual-Image (`Image1` `mtd4` 20 MiB + `Image2` `mtd7` 20 MiB) và kiểm tra cờ `Image1Stable` / CRC riêng, sẽ gây lỗi `Image1 Data Checksum --> Failed` và kẹt ở `Upgrade Mode~~`.
  - **Bắt buộc backup** trước khi ghi đè: phân vùng `u-boot` (`mtd1`), `config` (`mtd2`) và `factory` (`mtd3` — chứa hiệu chuẩn sóng Wi-Fi MT7615DN & MAC gốc).

## 4. Cứu hộ Soft-Brick U-Boot `Upgrade Mode~~` (`#state value = 1`) qua UART + TFTP

Khi nạp sai cách (ví dụ nạp qua Web UI OEM hoặc lỗi tải file), U-Boot gốc của `vAP-120WD` kiểm tra `check_image_validation()` thất bại ở cả 2 phân vùng và dừng ở màn hình:

```text
Image1 Data Checksum --> ...................................................Failed
Image1 Stable Flag --> Not stable
Image1 Try Counter --> 0
Image1: Broken Image2: Broken
Upgrade Mode~~
=================================================
#state value = 1
```

> [!IMPORTANT]
> Đây chỉ là trạng thái **Soft-Brick / Chờ cứu hộ** của U-Boot Ralink/MediaTek: phân vùng `Bootloader` (`0x0`) và hiệu chuẩn Wi-Fi `Factory` (`0x100000`) vẫn nguyên vẹn. Khôi phục hoàn toàn bằng cáp USB-TTL UART + TFTP theo 4 bước sau:

1. **Chuẩn bị TFTP Server trên máy tính:**
   - Tải file `*-viettel_vap-120wd-squashfs-factory.bin` tại [`?q=vAP-120WD`](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=vAP-120WD), kiểm tra khớp mã `SHA-256`, đổi tên ngắn gọn thành **`factory.bin`** và đặt vào thư mục gốc của phần mềm TFTP (`Tftpd64` trên Windows hoặc `in.tftpd` / `dnsmasq --enable-tftp` trên Linux).
   - Cắm dây LAN trực tiếp từ PC vào cổng **LAN1** (hoặc **LAN2**, không cắm cổng WAN).
   - Đặt IPv4 tĩnh cho card mạng PC là `192.168.1.10` (`255.255.255.0`), tạm tắt Firewall hoặc mở cổng `UDP 69` cho TFTP Server. *(Mẹo: có thể thêm IP phụ `10.10.10.3/24` nếu muốn dùng luôn dải IP mặc định của U-Boot MT7621).*
2. **Kết nối UART đúng thông số `57600 8N1`:**
   - Nối `TX`, `RX`, `GND` (mức áp **3.3V** — **không** nối chân `VCC` 3.3V/5V).
   - Mở PuTTY / Picocom / Minicom với tốc độ **`57600` baud, `8N1`, Flow Control = `None`** (bắt buộc tắt `RTS/CTS` & `XON/XOFF` để nhận phím bấm trong U-Boot).
3. **Ngắt vào mục `2` ngay khi vừa cấp nguồn (trước khi trôi vào `Upgrade Mode~~`):**
   - Rút nguồn router, đặt sẵn ngón tay lên phím **`2`** trong cửa sổ terminal UART, cắm nguồn lại và **gõ liên tục phím `2` trong 3 giây đầu** khi menu U-Boot xuất hiện (`2: Load system code then write to Flash via TFTP.`).
   - **CẢNH BÁO SỐNG CÒN:** Tuyệt đối **KHÔNG bấm phím `9`** (`Load Boot Loader code then write to Flash via TFTP`) để không ghi đè hỏng `u-boot` tại `0x0`.
4. **Xác nhận thông số TFTP & tự khởi động lại:**
   - Nhấn **`y`** khi được hỏi `Are you sure? (Y/N)`.
   - Nhập `Input device IP`: `192.168.1.1` → `Input server IP`: `192.168.1.10` → `Input Linux Kernel filename`: `factory.bin`.
   - Chờ U-Boot tải hết các dấu `#`, xóa và ghi NAND từ offset `0x140000` (`Done!`), router sẽ tự động reboot vào ImmortalWrt (`http://192.168.1.1`). Ngay sau khi đăng nhập SSH lần đầu, chạy `cat /proc/mtd` và sao lưu ngay `u-boot`, `config`, `factory` ra máy tính.
