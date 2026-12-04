# Hồ Sơ Kỹ Thuật: Viettel vG-421WD & vG-421WD-V2 (GPON ONT)

## 1. Kiến trúc khuyến nghị: Bridge Mode

`vG-421WD` / `vG-421WD-V2` là **Modem quang GPON ONT** tích hợp Wi-Fi 5 AC1200. Do phần điều khiển quang GPON OMCI gắn chặt với firmware nhà mạng, **không có OpenWrt cho dòng máy này**.

Mô hình vận hành ổn định nhất cho hệ thống mạng gia đình / doanh nghiệp nhỏ:

```text
Cáp quang Viettel ──▶ [vG-421WD: Bridge Mode] ──(LAN GbE)──▶ [Router OpenWrt/ImmortalWrt quay PPPoE VLAN 35]
```

## 2. Unlock Root Shell & Tắt Quản Trị Từ Xa (TR-069 / MQTT)

- Tham khảo kho [`EHVNArchive/unlock-421wd`](https://github.com/EHVNArchive/unlock-421wd) *(lưu ý: repo đã archived, kiểm thử trên FW `V2803241218`)*:
  - Kích hoạt Telnet/SSH tạm thời qua Console của Web UI.
  - Cấu hình Telnet tồn tại sau khi khởi động lại.
  - Vô hiệu hóa **TR-069 (CWMP)** và **TMSClient (MQTT)** để tránh nhà mạng tự động ghi đè cấu hình nội bộ sau khi bạn đã tinh chỉnh.
- **Cảnh báo:** Không xóa hoặc sửa các tham số đăng ký quang GPON; nên ghi lại thông số PPPoE & VLAN trước khi tắt TR-069.

## 3. Tự động hóa DDNS cho vG-421WD-V2

- Nếu bạn dùng trực tiếp `vG-421WD-V2` quay PPPoE, có thể chạy container/script [`KotVnn/custom-ddns-vg-421wd-v2`](https://github.com/KotVnn/custom-ddns-vg-421wd-v2) để theo dõi `messages.log` mỗi 3 giây qua HTTPS và tự động cập nhật IP WAN lên **Cloudflare DNS** ngay khi đổi IP PPP.
