# Đóng góp vào Viettel Router Hub

Hub này là danh mục. Sửa thông số sai có ích hơn thêm một dòng chưa có nguồn.

## Việc không đưa vào kho

- File firmware, dump ROM, bootloader độc quyền, `Factory` của một máy cụ thể.
- `sha256` tự tính hoặc chép từ trí nhớ. Chỉ điền khi trang release hoặc file `sha256sums` của đúng bản build công bố chuỗi đó.
- Mức `dts` khi chưa có URL file DTS. Mức `vendor` hoặc `bootlog` khi chưa có `source_url`.

## Mức bằng chứng

Mỗi revision trong `data/devices.json` có `evidence` và `verified_at` (`YYYY-MM-DD` của lần đối chiếu nguồn, không phải ngày sửa câu chữ).

| Mức | Khi nào dùng | Schema yêu cầu |
| :--- | :--- | :--- |
| `dts` | Số lấy từ file DTS đã liên kết trong `dts_urls` | `dts_urls` là danh sách URL https |
| `vendor` | Một trang hoặc kho công khai nêu đúng part number / profile | `source_url` https |
| `bootlog` | Đo từ bootlog hoặc UART của một máy | `source_url` https tới log đã công bố |
| `estimate` | Khoảng, brochure, hoặc chưa đo trên máy | `soc`, `ram` hoặc `flash` phải có dấu hiệu chưa chốt: khoảng số, `tùy lô`, `tham khảo`, `xác minh`, `+` |

`Ước lượng` trên README là cố ý. Đừng viết `128 MB` nếu chưa đo rồi gán `estimate` — schema sẽ từ chối. Viết `128 MB (tham khảo)` hoặc nâng mức khi có nguồn.

## Nối kho GitHub với thiết bị

`device_ids` trỏ tới `id` trong `data/devices.json`. Chỉ điền id của dòng máy mà kho đó thực sự nhắm tới (có trong README của kho, hoặc hồ sơ thiết bị của hub đã trích kho đó).

Để `device_ids` là `[]` khi công cụ chỉ ghi "router Viettel" mà chưa kiểm trên một model. Danh mục vẫn hiện kho đó ở bảng theo nhóm, và không gán nó vào từng máy.

`models` là nhãn đọc được. `device_ids` là khóa ngoại.

## Bản build

`builds` trên một thiết bị chỉ ghi profile, ref và artifact mà hồ sơ hoặc trang release đã nêu. `repo` phải là `full_name` đã có trong `data/repos.json`. `url` phải nằm trên đúng kho đó.

## Sửa và kiểm tra

```bash
python3 scripts/catalog.py --render
python3 scripts/catalog.py --check
python3 -m unittest discover -s tests -v
```

Gửi correction qua issue mẫu "Sai revision / sai offset", hoặc một pull request chỉ đụng `data/*.json`, hồ sơ trong `docs/devices/` và README sau khi render.
