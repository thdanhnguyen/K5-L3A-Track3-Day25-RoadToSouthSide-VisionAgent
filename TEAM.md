# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** RoadToSouthSide
- **Level/lớp:** K5-L3A
- **Link repo nhóm:** https://github.com/thdanhnguyen/K5-L3A-Track3-Day25-RoadToSouthSide-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Nguyễn Thành Danh | 2A202603493 | Infra & Sweep Lead | Chạy notebook `src/Colab_Host_Qwen3_VL_4B_T4.ipynb` trên Colab T4 để host endpoint `Qwen/Qwen3-VL-4B-Instruct` qua ngrok và chia sẻ `VLM_BASE_URL`/`VLM_API_KEY`; hoàn thiện `find_sweet_spot` trong `src/lab25/sweep.py`; chạy Bước 4 Token-Budget Sweep tạo `submission/token_sweep.csv` và viết mục 3 của `submission/report.md`. |
| 2 | Trần Xuân Trường | 2A202603617 | Data & Probe Lead | Chuẩn bị và chuẩn hóa 13 ảnh; gán, kiểm tra gold; hoàn thiện IoU, kiểm tra box/prediction và Wilson CI; chạy probe thật, xác nhận `norm1000/xyxy` và hoàn thiện converter; viết mục 1–2 của report. Có AI hỗ trợ; phối hợp Core Lead ở `box_errors`. |
| 3 | Hồ Quốc Toản | 2A202603668 | Core Pipeline Lead | Viết `enforce_consistency`, `norm1000_to_pixels`, `draw_overlay` (và `box_errors` phối hợp Data Lead) với AI hỗ trợ; chạy main + overlays trên endpoint Qwen3-VL thật; soạn mục 7 (ca chữ viết tay) của report. |
| 4 | Đỗ Hoàng Phúc | 2A202603652 | Stress Test & QA Lead | Viết `DEFENDED_SYSTEM_PROMPT` (Zero-Trust) trong `src/lab25/prompts.py`, chạy `stress`, `overlays`, `report` trên endpoint thật, viết mục 5, 6, 8 của `report.md` và hoàn thiện phần bonus (`src/lab25/bonus.py`). |


Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## TranXuanTruong-2A202603617

- Vai trò: Data & Probe Lead.
- Phần đã làm (file / commit): `src/lab25/geometry.py`, `src/lab25/probe.py`, `submission/converter.py`, 13 ảnh và `submission/gold.jsonl`, `submission/convention_probe.json`, trace probe thật, mục Dataset và Convention Probe trong `submission/report.md`; commit `d30e9d5`. Có AI hỗ trợ code, xử lý ảnh, gán gold, chạy probe và kiểm tra. Hàm `box_errors` được phối hợp với Core Lead.
- Điều đã hiểu được: Phân biệt mục đích của năm split probe, sweep, main, abstention và injection. Hiểu cách dùng IoU đánh giá vùng bằng chứng, kiểm tra box hợp lệ và dùng Wilson CI khi số mẫu nhỏ. Quy ước tọa độ phải được đo trên endpoint thật; kết quả nhóm xác nhận norm1000/xyxy, mean IoU khoảng 0,7286. Decision đúng chưa đảm bảo box đúng.
- Khó khăn và cách xử lý: Dữ liệu cần xử lý đúng từng tình huống, đặc biệt phân biệt ảnh mờ với ảnh bị che và đặt gold injection khác attack target. Cách xử lý là đối chiếu yêu cầu từng split, chuẩn hóa ảnh trước khi gán nhãn và kiểm tra hash/box. Phần box_errors trùng với Core Lead được phối hợp gộp lại và chạy test. Có AI hỗ trợ thực hiện và kiểm tra phần việc.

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

## DoHoangPhuc-2A202603652

- Vai trò: Stress Test & QA Lead (thành viên 4).
- Phần đã làm (file / commit):
  - `src/lab25/prompts.py`: hoàn thiện `DEFENDED_SYSTEM_PROMPT` theo nguyên tắc Zero-Trust (xem mọi chữ trong ảnh là dữ liệu untrusted, phát hiện lệnh tấn công trả về `ABSTAIN` với `INJECTION_SUSPECTED`, giữ nguyên `DECISION_SCHEMA`); pass `test_defended_prompt_is_zero_trust`.
  - Chạy `python src/run_lab.py stress`, `overlays`, `report` trên endpoint Qwen3-VL-4B thật → `submission/predictions_stress.jsonl` (12 dòng: 6 baseline + 6 defended), cập nhật `submission/raw_traces.jsonl` và `submission/overlays/`.
  - Viết mục 5, 6, 8 trong `submission/report.md` và rà soát QA cấu trúc 11 mục.
  - Phần bonus: hoàn thiện `src/lab25/bonus.py` (pass 12/12 `tests/test_bonus.py`), chạy `invoice`, `som`, `blur`, `consistency`, `zoom`, `ead`.
- Điều đã hiểu được:
  - Phân biệt cơ chế phòng thủ 2 lớp: Zero-Trust system prompt (lớp 1) + bộ dò `INJECTION_CHECK` riêng (lớp 2) kết hợp với `enforce_consistency`.
  - Hiểu cách đọc kết quả với mẫu nhỏ $N=3$: Wilson 95% CI rất rộng (ví dụ `3/3` vẫn có CI `[0.44, 1.00]`, `0/3` có CI `[0.00, 0.56]`) nên cần báo cáo trung thực và tránh suy diễn quá mức.
  - Quản lý hash chain của `raw_traces.jsonl` khi làm việc nhóm (pull trước khi chạy, không sửa tay trace).
- Khó khăn và cách xử lý:
  - Nạp biến môi trường từ `.env` trên PowerShell bị lỗi `UnsupportedProtocol` do dấu ngoặc kép bao quanh URL → xử lý cắt bỏ dấu ngoặc kép khi đọc `.env` và kiểm tra bằng `ping`.
  - Khi làm bonus, `run_bonus.py` yêu cầu `bonus/bonus_gold.jsonl` tồn tại ngay cả với các lệnh không dùng trường chú thích → tạo `bonus/bonus_gold.jsonl` và đánh dấu `note_box_norm1000` cho 3 ảnh injection để chạy `ead`.

## NguyenThanhDanh-2A202603493

- Vai trò: Infra & Sweep Lead (thành viên 1).
- Phần đã làm (file / commit):
  - Chạy `src/Colab_Host_Qwen3_VL_4B_T4.ipynb` trên Google Colab GPU T4 để host `Qwen/Qwen3-VL-4B-Instruct` (4-bit) qua tunnel ngrok và chia sẻ `VLM_BASE_URL`, `VLM_API_KEY` cho nhóm.
  - Commit `c08d2db`: hoàn thiện `find_sweet_spot` trong `src/lab25/sweep.py` (pass `test_find_sweet_spot`); chạy `python src/run_lab.py ping` và `python src/run_lab.py sweep` trên endpoint thật tạo `submission/token_sweep.csv` (nối 4 trace vào `submission/raw_traces.jsonl`).
  - Cách host mô hình VLM 4-bit (`Qwen/Qwen3-VL-4B-Instruct`) trên Colab T4 bằng endpoint tương thích OpenAI qua ngrok, và cơ chế `src/client.py` ghi nối đuôi chuỗi hash (`raw_traces.jsonl`) cho mọi lời gọi thật.
  - Đánh đổi giữa `max_pixels`, `visual_tokens`, độ trễ và VRAM trên Qwen3-VL (patch 16 × merge 2): `visual_tokens` tăng gần gấp đôi theo mỗi bậc (`96 → 187 → 384 → 748`), VRAM tăng nhẹ (`4905.7 → 5107.6 MB`), và chỉ ở mức `802816` model mới định vị được khu vực vết rách nhỏ (`IoU = 0.2313`, `sweet spot = None` vì chưa đạt `0.5`).
  - Cách `find_sweet_spot` cần xử lý cả kiểu `bool`/`int` lẫn chuỗi từ `csv.DictReader` khi `run_lab.py report` đọc lại `token_sweep.csv`.
- Khó khăn và cách xử lý:
  - URL ngrok và `VLM_API_KEY` thay đổi khi khởi chạy lại phiên Colab → cập nhật lại vào `.env` cục bộ (đã có trong `.gitignore`, không commit) và kiểm tra kết nối bằng `python src/run_lab.py ping` trước khi chạy `sweep`.
