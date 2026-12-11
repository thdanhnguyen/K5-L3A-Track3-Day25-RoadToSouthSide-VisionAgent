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
| 3 | Hồ Quốc Toản | 2A202603668 | Core Pipeline Lead | Viết `enforce_consistency`, `norm1000_to_pixels`, `draw_overlay` (và `box_errors` phối hợp Data Lead) với AI hỗ trợ; chạy main + overlays trên endpoint Qwen3-VL thật; soạn mục 7 (ca chữ viết tay) của report. |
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

## HoQuocToan-2A202603668

- Vai trò: Core Pipeline Lead (thành viên 3).
- Phần đã làm (file / commit):
  - `eaf65d5`: `src/lab25/pipeline.py` — `enforce_consistency` (chuẩn hoá decision/abstain/reason, ép đầu ra hỏng về ABSTAIN + MISSING_EVIDENCE và ghi `consistency_fix`); `src/lab25/overlay.py` — `norm1000_to_pixels`, `draw_overlay` (gold xanh lá, pred đỏ, nhãn GOLD/PRED, caption); `src/lab25/geometry.py` — `box_errors` (viết trước để pipeline chạy được, Data Lead bổ sung kiểm tra số hữu hạn). Có AI hỗ trợ viết code; đã tự đọc và chạy test từng hàm.
  - `0bd5236`: chạy `run_lab.py main` trên endpoint Qwen3-VL-4B thật → `submission/predictions_main.jsonl` (3 dòng, đều hợp lệ theo `prediction_errors`), 3 trace main nối tiếp vào `raw_traces.jsonl`; chạy `run_lab.py overlays` → `submission/overlays/`.
  - Kiểm thử: 6 test public của phần mình pass; chạy thử toàn luồng main → overlays → stress bằng mock-vlm và ảnh synthetic trong thư mục tạm trước khi gọi model thật.
- Điều đã hiểu được:
  - Box đi qua nhiều lớp: VLM trả box thô → `converter.py` đổi về chuẩn 0–1000 xyxy → `enforce_consistency` gác cổng → ghi file nộp → chấm IoU với gold. Thang 0–1000 là toạ độ chuẩn để lưu và chấm; overlay chỉ đổi ngược ra pixel để vẽ.
  - `box_errors` chỉ kiểm box hợp lệ về hình thức; box có khoanh trúng vùng bằng chứng hay không là việc của IoU.
  - Decision đúng chưa có nghĩa là grounding đúng: ở main, cả 3 ảnh đều APPROVE khớp gold, nhưng IoU chỉ 0.036 (`dmg_01`, model khoanh cả thùng thay vì lỗ thủng nhỏ), 0.342 (`inv_01`, chữ viết tay, ảnh mờ) và 0.729 (`pod_01`).
  - `raw_traces.jsonl` là hash chain: chỉ một máy được gọi model tại một thời điểm, phải pull trước và push ngay sau khi chạy.
- Khó khăn và cách xử lý:
  - `pip install -r requirements.txt` lỗi `UnicodeDecodeError` trên Windows (cp1252 đọc chú thích tiếng Việt) → bật `PYTHONUTF8=1`.
  - Biến `VLM_BASE_URL` / `VLM_API_KEY` mất khi mở terminal mới → để trong `.env` cục bộ (đã bị `.gitignore` chặn) và nạp bằng script, không đưa key vào repo.
  - `enforce_consistency` phụ thuộc `box_errors` của Data Lead khi phần đó chưa có → viết trước theo docstring, báo nhóm; Data Lead bổ sung trên cùng commit, không bị conflict.
  - Chưa có ảnh và converter thật thì chưa chạy main được → kiểm toàn luồng bằng mock + converter tạm ngoài repo, chờ Data Lead push rồi mới gọi model thật, và kiểm lại hash chain sau mỗi lần pull.
