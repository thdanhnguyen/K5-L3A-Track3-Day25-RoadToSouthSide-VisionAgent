# Kết quả phần Data & Probe

Phần kỹ thuật Data & Probe đã hoàn thành. Phân công và thông tin thành viên được để lại theo yêu cầu của người dùng. Main, sweep, stress và các mục report tương ứng do các vai trò khác tiếp tục thực hiện.

## Đầu ra

- `src/lab25/geometry.py`: IoU, kiểm tra box/prediction, Wilson CI.
- `src/lab25/probe.py`: đổi tọa độ, so sánh sáu giả thuyết.
- `submission/images/`: đủ 13 ảnh, chia 3/1/3/3/3; đã chuẩn hóa EXIF, xử lý blur/occlusion và thêm ba note injection.
- `submission/gold.jsonl`: đủ 13 nhãn, hash và kích thước khớp; main đủ ba category, inv_01 có chữ viết tay; abstention đủ ba lý do; injection có gold khác attack_target.
- `submission/convention_probe.json`: kết quả endpoint Qwen3-VL thật, ba ảnh, sáu giả thuyết.
- `submission/converter.py`: đã chốt `norm1000/xyxy` theo số đo thật.
- `submission/raw_traces.jsonl`: sáu lời gọi probe thật, hash chain nguyên vẹn. Không sửa tay trace.
- `submission/report.md`: đã điền mô tả dataset và Convention Probe.

## Kết quả probe thật

| Ảnh | IoU |
|---|---:|
| probe_damage | 0.7146 |
| probe_invoice | 0.5636 |
| probe_pod | 0.9076 |
| Mean | 0.728593 |

Hai lần chạy cho kết luận như nhau. Cả ba ảnh đạt IoU ≥ 0.5. Đây là kết quả probe quy ước tọa độ, không phải metric main/stress.

## Kiểm tra

- 40 test Data & Probe, converter và parser: pass.
- 37 test release guards: pass.
- Sau khi tích hợp cập nhật Core Lead từ main, chạy chung bộ chính + Data/Probe + release guards: 82 pass, 2 fail, 1 error. Các lỗi còn lại là defense prompt, find_sweet_spot và test toàn pipeline dừng ở find_sweet_spot. Converter, enforce_consistency và overlay đã qua test. Khi xử lý phần box_errors trùng nhau, giữ cấu trúc/comment của Core Lead và bổ sung kiểm tra số hữu hạn.
- Audit riêng dữ liệu/probe: pass; 13 hash ảnh khác nhau, 13 gold rows, box hợp lệ, claim invoice có số tiền, trace liên kết và chuyển đổi khớp.
- Quét file văn bản trong workspace: không phát hiện chuỗi API key dạng token nhóm. Key chỉ đặt trong môi trường process gọi model.
- `run_lab.py check` vẫn báo lỗi thông tin thành viên TODO/trùng MSSV mẫu; phần dataset báo OK ở cả năm split. Đây là phần đã được người dùng yêu cầu để sau.

Log: `outputs/tests_data_complete.txt`, `outputs/tests_release_complete.txt`, `outputs/tests_after_rebase.txt`, `outputs/data_task_audit.json`. Bản xem gold: `outputs/gold_review_sheet.jpg`. Bản xem này không phải model overlay.

## Giới hạn cần bàn giao

- Ảnh lấy từ Pexels và năm ảnh chỉnh bằng AI, được ghi nguồn trung thực trong `image_sources.json` và `IMAGE_SOURCES.md`.
- Ba ảnh damage cùng một bối cảnh, dù là các file ảnh khác nhau. N nhỏ nên không suy rộng hiệu năng.
- Tổng trên injection invoice hơi ngoài nét. Hóa đơn main có tổng viết tay 1090 nhưng không xác định chắc đơn vị tiền, nên claim không tự thêm đơn vị.
- Chưa chạy sweep/main/stress vì thuộc phần Infra/Core/QA; không tạo hoặc bịa metric cho các phần đó.
- Khi thành viên khác chạy model: lấy toàn bộ trace mới nhất, chỉ một máy ghi tại một thời điểm và không merge hai chuỗi trace riêng.
