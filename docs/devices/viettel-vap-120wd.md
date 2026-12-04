# Hồ Sơ Kỹ Thuật: Viettel vAP-120WD (Home WiFi 5 AC1200)

## 1. Thông số phần cứng xác thực

Dựa trên phân tích DTS và dump MTD từ cộng đồng ([`cuongpipe/120wd`](https://github.com/cuongpipe/120wd)):

- **SoC:** MediaTek **MT7621AT** (Dual-core MIPS 880 MHz)
- **Wi-Fi:** MediaTek **MT7615DN** (Dual-band AC1200: 2.4 GHz 300 Mbps + 5 GHz 867 Mbps)
- **Cổng kết nối:** 1x WAN Gigabit + 2x LAN Gigabit
- **Firmware OEM phổ biến:** `vAP-1.82-230928`

## 2. Mở SSH không cần hàn UART (Khuyến nghị)

1. Xuất file sao lưu cấu hình (backup) từ giao diện quản trị web của `vAP-120WD`.
2. Sử dụng công cụ Python offline [`Tiendepchai/vap120wd-openssh`](https://github.com/Tiendepchai/vap120wd-openssh) (`vap120wd_backup_ssh_clone.py`):
   - Giải mã file backup `AES-256-CBC` và kiểm tra mã băm `MD5`.
   - Patch cấu hình trong gói TAR để kích hoạt dịch vụ SSH.
   - Mã hóa lại file backup và upload ngược lên router qua Web UI.

## 3. Chuyển sang OpenWrt (Nâng cao)

- Tham khảo file Device Tree (`mt7621_viettel_vap-120wd.dts.txt`), sơ đồ phân vùng MTD và hướng dẫn nạp ảnh OpenWrt qua **UART TFTP** tại [`cuongpipe/120wd`](https://github.com/cuongpipe/120wd).
- **Bắt buộc backup** trước khi ghi đè: `bootloader.bin`, `factory.bin` (hiệu chuẩn sóng Wi-Fi MT7615DN) và `config.bin`.
