# Hồ Sơ Kỹ Thuật: ZTE ZXHN H3601P / HV3601P / H3600 (Home WiFi 6)

## 1. Cảnh báo quan trọng về Hardware Revision

Dòng **ZTE ZXHN H3601P** (cùng các biến thể nhà mạng **HV3601P** và **H3600**) phân phối bởi Viettel tồn tại **nhiều phiên bản bo mạch khác nhau** tùy lô sản xuất.

- **Bản V9 (đã có nghiên cứu OpenWrt chuyên sâu):** Sử dụng SoC **Sanechips ZX279128S** (Dual-core ARM Cortex-A9 + NPU), Flash **256 MiB SPI-NAND**, Wi-Fi 6 dùng `mt76`. Tài liệu mổ xẻ và port OpenWrt độc lập nằm tại [`wmemcmp/h3601p`](https://github.com/wmemcmp/h3601p).
- **Các lô OEM khác:** Có thể khác SoC hoặc chip Flash. **Tuyệt đối không nạp ảnh firmware V9 lên máy chưa kiểm chứng đúng chip qua UART.**

## 2. Cách kiểm tra trước khi can thiệp

1. Mở vỏ kiểm tra nhãn PCB và mã in trực tiếp trên chip SoC / Flash (hoặc nối USB-TTL UART 3.3V để đọc bootlog).
2. Xác định rõ mục đích:
   - Nếu chỉ cần dùng làm **Access Point Wi-Fi 6** hoặc **Mesh phụ**: Ưu tiên cấu hình AP Mode / Bridge trên firmware gốc để giữ hiệu năng phần cứng ổn định, tránh rủi ro brick.
   - Nếu nghiên cứu port OpenWrt trên **H3601P V9**: Tham khảo quy trình dump toàn bộ SPI-NAND trước khi ghi tại [`wmemcmp/h3601p`](https://github.com/wmemcmp/h3601p).

## 3. Tự động hóa trên Firmware gốc

- [`byGOG/ZTE-H3601P`](https://github.com/byGOG/ZTE-H3601P) *(hiện trả HTTP 404 / không còn khả dụng)*: Script Python cũ hỗ trợ khởi động lại ZTE H3601P tự động và kiểm tra sự thay đổi IP WAN.
