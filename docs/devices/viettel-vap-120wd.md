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
- **Nguồn DTS chuẩn Kernel 6.18:** [`mt7621_viettel_vap-120wd.dts`](https://github.com/Doanduy09/Duydoan-IPQ-MDT/blob/master/target/linux/ramips/dts/mt7621_viettel_vap-120wd.dts) (đã chuẩn hóa `nvmem-layout`, khắc phục các điểm chưa hoàn thiện trên PR upstream chưa merge [`openwrt/openwrt#16610`](https://github.com/openwrt/openwrt/pull/16610) & [`cuongpipe/120wd`](https://github.com/cuongpipe/120wd)).
- **Cảnh báo chống Brick:**
  - **TUYỆT ĐỐI KHÔNG** upload trực tiếp ảnh OpenWrt (kể cả bản tự build từ PR `openwrt#16610`) qua trang **Web UI Upgrade Firmware** của firmware gốc Viettel OEM (`vAP-1.82-230928`). Trình nâng cấp OEM dùng layout Dual-Image (`Image1` `mtd4` 20 MiB + `Image2` `mtd7` 20 MiB) và kiểm tra cờ `Image1Stable` / CRC riêng, sẽ gây lỗi `Image1 Data Checksum --> Failed` và kẹt ở `Upgrade Mode~~`.
  - **Bắt buộc backup** trước khi ghi đè: phân vùng `u-boot` (`mtd1`), `config` (`mtd2`) và `factory` (`mtd3` — chứa hiệu chuẩn sóng Wi-Fi MT7615DN & MAC gốc).

## 4. Cứu hộ Soft-Brick U-Boot `Upgrade Mode~~` (`#state value = 1`) qua UART + TFTP

Khi nạp sai cách (ví dụ nạp qua Web UI OEM hoặc lỗi tải file), U-Boot gốc của `vAP-120WD` (`U-Boot 1.1.3 Oct 24 2023` / `Ralink UBoot 5.0.0.0`) kiểm tra `check_image_validation()` thất bại ở cả 2 phân vùng, đọc 1 byte đầu Serial Number tại `Factory + 0x9080` (`0x109080`), in `#state value = 1` và dừng ở màn hình:

```text
Image1 Data Checksum --> ...................................................Failed
Image1 Stable Flag --> Not stable
Image1 Try Counter --> 0
Image1: Broken Image2: Broken
Upgrade Mode~~
=================================================
#state value = 1
```

> [!WARNING]
> **Cơ chế khóa UART sau `#state value = 1` (xác minh từ mã máy `bootloader.bin` `0x07c48–0x07d68`):**
> Ngay sau khi in `#state value = 1`, U-Boot **CHƯA** in menu ngay mà mở cửa sổ **0.5 giây (`50 × 10 ms`)** chờ đúng **byte 1 = `ESC` (`0x1B`)**, sau đó chờ tối đa **1.0 giây (`100 × 10 ms`)** đúng **byte 2 = `=` (`0x3D`)**.
> - Nếu bấm phím **`2`** liên tục ngay khi cắm nguồn (hoặc bấm đúp `ESC`), lệnh `0x07cc0` (`bne v0, 0x1B, 0x07d4c`) / `0x07cf0` (`!= '='`) thoát ngay và thực thi `*(volatile uint32_t *)0xbe000060 |= 0x2` (`MT7621 GPIOMODE` bit 1 = chuyển chân `UART1/ttyS0` sang GPIO), **ngắt cứng tín hiệu UART** trước khi kịp gọi `OperationSelect()`.
> - Chỉ khi gửi đúng 2 byte **`ESC` rồi `=` (`\x1b=`)**, U-Boot mới giữ nguyên chân UART và hiển thị menu `Please choose the operation:` (`bootdelay=2` giây).

> [!IMPORTANT]
> Đây chỉ là trạng thái **Soft-Brick / Chờ cứu hộ** của U-Boot Ralink/MediaTek: phân vùng `Bootloader` (`0x0`) và hiệu chuẩn Wi-Fi `Factory` (`0x100000`) vẫn nguyên vẹn. Khôi phục qua cáp USB-TTL UART + TFTP theo 4 bước sau:

1. **Chuẩn bị TFTP Server trên máy tính:**
   - Tải file `*-viettel_vap-120wd-squashfs-factory.bin` tại [`?q=vAP-120WD`](https://doanduy09.github.io/Duydoan-IPQ-MDT/?q=vAP-120WD), kiểm tra khớp mã `SHA-256`, đổi tên ngắn gọn thành **`factory.bin`** và đặt vào thư mục gốc của phần mềm TFTP (`Tftpd64` trên Windows hoặc `in.tftpd` / `dnsmasq --enable-tftp` trên Linux).
   - Cắm dây LAN trực tiếp từ PC vào cổng **LAN1** (hoặc **LAN2**, không cắm cổng WAN).
   - Đặt IPv4 tĩnh cho card mạng PC là `192.168.1.10` (`255.255.255.0`), tạm tắt Firewall hoặc mở cổng `UDP 69` cho TFTP Server. *(Mặc định trong env U-Boot máy là `ipaddr=10.10.10.123` / `serverip=10.10.10.3`; bạn có thể đặt thêm IP phụ `10.10.10.3/24` trên PC để dùng thẳng).*
2. **Kết nối UART đúng thông số `57600 8N1`:**
   - Nối `TX` USB-TTL → `RX` router, `RX` USB-TTL → `TX` router, `GND` chung (mức áp **3.3V** — **không** nối chân `VCC` 3.3V/5V). Kiểm tra kỹ mối hàn chân `RX` trên bo mạch vì dù `TX` router vẫn in log tốt, tuột chân `RX` sẽ không gửi được `ESC`/`=`.
   - Khi dùng terminal (PuTTY / TeraTerm / Picocom / Minicom), đặt **`57600` baud, `8N1`, Flow Control = `None`** (bắt buộc tắt `RTS/CTS` & `XON/XOFF`).
3. **Mở khóa menu U-Boot bằng chuỗi `ESC` + `=` rồi chọn `2`:**
   - **Cách A — Script Python `pyserial` (khuyên dùng, không trượt cửa sổ 0.5 giây):** cài `pip install pyserial`, lưu script dưới đây thành `vap120wd_unlock.py`, chạy `python vap120wd_unlock.py COM3` (Linux: `/dev/ttyUSB0`) rồi cắm nguồn router:

```python
import sys, time, threading
import serial

PORT = sys.argv[1] if len(sys.argv) > 1 else "COM3"
BAUD = 57600

with serial.Serial(PORT, BAUD, timeout=0.005, rtscts=False, dsrdtr=False, xonxoff=False) as ser:
    ser.reset_input_buffer()
    ser.reset_output_buffer()
    print(f"[*] Opened {PORT} @ {BAUD} 8N1. Power-cycle vAP-120WD now...")
    tail, unlocked, picked_2, got_any, warned, t0 = b"", False, False, False, False, time.monotonic()
    while not picked_2:
        chunk = ser.read(ser.in_waiting or 1)
        if chunk:
            got_any = True
            sys.stdout.buffer.write(chunk); sys.stdout.buffer.flush()
            tail = (tail + chunk)[-128:]
            if not unlocked and b"#state value =" in tail:
                time.sleep(0.010); ser.write(b"\x1b"); ser.flush()
                time.sleep(0.015); ser.write(b"="); ser.flush()
                unlocked = True
                print("\n[!] Sent ESC + '=' after '#state value ='", flush=True)
            if unlocked and not picked_2 and b"Please choose" in tail:
                time.sleep(0.020); ser.write(b"2"); ser.flush()
                picked_2 = True
                print("\n[!] Sent '2' (no Enter) to freeze bootdelay=2s menu", flush=True)
        elif not got_any and not warned and time.monotonic() - t0 > 60:
            warned = True
            print("\n[-] No UART data after 60s. Check TX/RX swap, GND, 3.3V, 57600 8N1.", flush=True)
    stop = threading.Event()
    def reader():
        while not stop.is_set():
            d = ser.read(ser.in_waiting or 1)
            if d: sys.stdout.buffer.write(d); sys.stdout.buffer.flush()
    th = threading.Thread(target=reader, daemon=True); th.start()
    print("[*] Interactive raw mode (Ctrl+C to exit).", flush=True)
    try:
        if sys.platform == "win32":
            import msvcrt
            while (ch := msvcrt.getch()) != b"\x03":
                ser.write(ch); ser.flush()
        else:
            import termios, tty
            fd = sys.stdin.fileno(); old = termios.tcgetattr(fd)
            try:
                tty.setcbreak(fd)
                while (ch := sys.stdin.buffer.read(1)) and ch != b"\x03":
                    ser.write(ch); ser.flush()
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old)
    except KeyboardInterrupt:
        pass
    finally:
        stop.set(); th.join(timeout=0.5)
```

   - **Cách B — Gõ tay trên PuTTY / TeraTerm:** **KHÔNG** bấm phím gì lúc mới cắm nguồn; vừa thấy `#state value = 1` thì bấm **`Esc`** (đúng 1 lần) → **`=`** (đúng 1 lần) → menu hiện ra thì bấm **`2`** trong vòng 2 giây.
   - **CẢNH BÁO SỐNG CÒN:** Tuyệt đối **KHÔNG bấm phím `9`** (`Load Boot Loader code then write to Flash via TFTP`) để không ghi đè hỏng `u-boot` tại `0x0`.
4. **Xác nhận thông số TFTP (và lưu ý cổng mật khẩu U-Boot `Oct 24 2023`):**
   - Nhấn **`y`** khi được hỏi `Are you sure? (Y/N)`, nhập `Input device IP`: `192.168.1.1` (hoặc `10.10.10.123`) → `Input server IP`: `192.168.1.10` (hoặc `10.10.10.3`) → `Input Linux Kernel filename`: `factory.bin`.
   - Chờ U-Boot tải hết các dấu `#`, xóa và ghi NAND từ offset `0x140000` (`Done!`), router sẽ tự động reboot vào ImmortalWrt (`http://192.168.1.1`). Ngay sau khi đăng nhập SSH lần đầu, chạy `cat /proc/mtd` và sao lưu ngay `u-boot`, `config`, `factory` ra máy tính.
   - **Lưu ý cổng mật khẩu SHA-256 (`0x07fa0–0x08168`):** Trên bản U-Boot `Oct 24 2023`, khi chọn mục khác `'3'` (như `'2'`), U-Boot có thể yêu cầu mật khẩu (hiện dấu `*`, băm `SHA-256`, nhập sai hỏi lại chứ không khóa máy). Ngoài ra nhánh `BootType == '3'` trên bản này gọi thẳng `do_bootm` (không kèm `do_tftpd` cứu hộ tự động).
   - **Lưu ý cứu hộ phần cứng (nếu bị khóa mật khẩu nhà mạng):** Flash của `vAP-120WD` là **GigaDevice `GD9FU1G8F2A` (`C8 D1 80 95 40`) — 128 MB Parallel SLC NAND chân `TSOP-48` (3.3V, page `2048+64`, 4-bit HW ECC)**. **KHÔNG** dùng kẹp 8 chân SPI `CH341A`; phải dùng đế nạp `TSOP-48` (`XGecu T48 / T56 / TL866II Plus / RT809H`) và đọc **backup toàn bộ chip (đặc biệt phân vùng `Factory` tại `0x100000`)** trước khi nạp bootloader mở (`Breed` / `KeenBOOT`).
