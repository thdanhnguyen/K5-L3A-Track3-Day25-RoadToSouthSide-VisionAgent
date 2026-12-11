# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** TODO (khớp `group_name` trong `submission/group_info.json`)
- **Level/lớp:** TODO (ghi đúng mã level/lớp do coach công bố, áp dụng cả L3 và L4)
- **Link repo nhóm:** TODO

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | TODO | TODO | Infra & Sweep Lead | TODO |
| 2 | Trần Xuân Trường | 2A202603617 | Data & Probe Lead | Hoàn thiện geometry, dataset/gold, probe và converter với AI hỗ trợ; phối hợp Core Lead ở box_errors; bổ sung mục 1–2 của report. |
| 3 | TODO | TODO | Core Pipeline Lead | TODO |
| 4 | TODO | TODO | Stress Test & QA Lead | TODO |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## TranXuanTruong-2A202603617

- Vai trò: Data & Probe Lead.
- Phần đã làm (file / commit): `src/lab25/geometry.py`, `src/lab25/probe.py`, `submission/converter.py`, 13 ảnh và `submission/gold.jsonl`, `submission/convention_probe.json`, trace probe thật, mục Dataset và Convention Probe trong `submission/report.md`; commit `d30e9d5`. Có AI hỗ trợ code, xử lý ảnh, gán gold, chạy probe và kiểm tra. Hàm `box_errors` được phối hợp với Core Lead.
- Điều đã hiểu được: Trường tự bổ sung theo những gì đã nắm được, ví dụ IoU, Wilson CI, phân biệt các split và đo quy ước tọa độ.
- Khó khăn và cách xử lý: Trường tự bổ sung trải nghiệm thực tế của mình; không suy từ phần việc assistant đã thực hiện.
