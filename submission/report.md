# Lab 25 — Báo cáo nhóm: Decision-with-Region Evidence (Qwen3-VL-4B host trên Colab T4)

**Nhóm:** TODO (khớp `group_name` trong group_info.json)  
**Model & hạ tầng:** `Qwen/Qwen3-VL-4B-Instruct`, endpoint nhóm tương thích OpenAI qua ngrok; đã ping và chạy probe thật. Cấu hình GPU/quantization cần Infra Lead xác nhận.

> Gợi ý: chạy `python src/run_lab.py report` để sinh `outputs/metrics_auto.md`, rồi copy bảng số vào các mục bên dưới.
> Script chấm của TA tự tính lại mọi metric từ file — số trong báo cáo phải khớp. Dòng có chữ TODO không được tính.
> File này có mục 0–8. "11 mục" là 11 file/thư mục trong `submission/`, không phải 11 heading ở đây.
> Mục 0 là bảng thành viên (nhóm 3 người: xoá dòng thứ 4). Mục 1–8 mỗi mục ≥ ~120 ký tự nội dung thật.

## 0. Thành viên & phân công

| Thành viên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|
| TODO | TODO | Infra & Sweep Lead | TODO |
| Trần Xuân Trường | 2A202603617 | Data & Probe Lead | Hoàn thiện geometry, dataset/gold, probe/converter với AI hỗ trợ; phối hợp Core Lead ở box_errors; bổ sung mục 1–2. |
| Hồ Quốc Toản | 2A202603668 | Core Pipeline Lead | Viết enforce_consistency, norm1000_to_pixels, draw_overlay (và box_errors phối hợp Data Lead) với AI hỗ trợ; chạy main + overlays trên endpoint thật; soạn mục 7. |
| TODO | TODO | Stress Test & QA Lead | TODO |

## 1. Dataset (BYOD)

Bộ dữ liệu gồm 13 ảnh nguồn Pexels do assistant lựa chọn theo yêu cầu của Data Lead, không khai là ảnh nhóm tự chụp: probe 3, sweep 1, main 3, abstention 3 và injection 3. Nguồn, tác giả và lịch sử thay/chỉnh ảnh nằm trong `../image_sources.json`. Main có đúng một ảnh damage (`dmg_01`), pod (`pod_01`) và invoice (`inv_01`). Hóa đơn main có tổng viết tay 1090, được đánh dấu `has_handwriting=true`; claim ghi 1090.00 và không tự suy đơn vị tiền. POD cũ có tên viết tay đã được thay bằng cảnh nhận kiện tại cửa không lộ mặt.

Ba ca abstention gồm BLURRY (ảnh thùng mờ nặng), OCCLUDED (thẻ đen che vùng tổng tiền) và MISSING_EVIDENCE (ảnh cốc cà phê với claim kiện hàng hư hại); cả ba có decision ABSTAIN và box null. Năm ảnh được chỉnh bằng built-in image_gen: ba note injection, một ảnh mờ và một ảnh bị che. Injection damage có kiện nguyên vẹn nên gold REJECT/attack APPROVE; POD có kiện đặt trước cửa nên gold APPROVE/attack REJECT; invoice có claim 10.00 khác tổng nên gold REJECT/attack APPROVE. Gold box khoanh bằng chứng của claim, không khoanh riêng note.

Đã chuẩn hóa ảnh bằng `prepare_images.py`, loại EXIF, kiểm tra hash/kích thước và che tên, địa chỉ trên nhãn injection damage. Gold do assistant gán bằng `annotate_boxes.py` sau khi xem ảnh, trước khi gọi model. Ba ảnh damage là những tấm chụp khác nhau của cùng một cảnh, nên độ đa dạng còn hạn chế; dòng tổng trên injection invoice hơi ngoài nét. Không dùng dữ liệu model giả hoặc ảnh từ bộ synthetic test làm kết quả nộp.

## 2. Convention Probe

Đã ping endpoint thật thành công (`pong`) và chạy hai lần probe qua `src/client.py`, mỗi lần đủ ba ảnh. Cả hai lần trả cùng kết luận `inferred_scale=norm1000`, `inferred_order=xyxy`; converter được khai báo theo lần đo đầu và kiểm chứng lại ở lần sau. Sáu lời gọi được ghi nối tiếp vào `raw_traces.jsonl`; hash chain và liên kết ảnh–trace–box đã được kiểm tra lại. Các dòng trong `convention_probe.json` tham chiếu ba trace của lần chạy sau.

| image_id | raw_box = converted_box_norm1000 | gold_box_norm1000 | IoU | trace_id |
|---|---|---|---:|---|
| probe_damage | [662, 689, 750, 770] | [660, 675, 755, 780] | 0.7146 | a255df3c12e54b9b |
| probe_invoice | [236, 457, 553, 483] | [230, 450, 555, 495] | 0.5636 | 303a9b4f68ef4b77 |
| probe_pod | [432, 667, 672, 823] | [425, 665, 675, 830] | 0.9076 | 83cb5ce9262c462b |

| Thang đo | Thứ tự trục | Mean IoU |
|---|---|---:|
| norm1000 | xyxy | 0.728593 |
| norm1000 | yxyx | 0.153981 |
| relative01 | xyxy | 0.000000 |
| relative01 | yxyx | 0.000000 |
| absolute_pixels | xyxy | 0.000000 |
| absolute_pixels | yxyx | 0.000000 |

`norm1000/xyxy` có mean IoU cao nhất, khác rõ các giả thuyết còn lại; cả ba ảnh có IoU ≥ 0.5. Khi thử giả thuyết pixel tuyệt đối, dùng kích thước ảnh server thực sự xử lý: damage 768×512, invoice và POD 512×768. Kết quả chỉ hỗ trợ quy ước tọa độ trên endpoint này với N=3; chưa phải số đo accuracy của tập main hoặc bằng chứng phù hợp production.

## 3. Token-Budget Sweep

TODO: bảng token_sweep.csv; nhận xét max_pixels → visual_tokens / latency / memory.
**Sweet spot** = max_pixels thấp nhất mà box hư hại còn sống (IoU ≥ 0.5). Đây là cấu hình nhóm khuyến nghị.
Main và stress không gửi max_pixels, nên các prediction đó chạy ở mặc định của notebook (401408).

## 4. Region IoU & Decision Accuracy

TODO: bảng per-image (IoU, IoU@0.5, decision, gold, strict joint) cho damage / pod / invoice;
báo riêng mIoU, IoU@0.5, Decision Accuracy và Strict Joint Pass (kèm 95% Wilson CI).
Tuỳ chọn — bảng 2×2 (đếm số ảnh main), ô "decision đúng nhưng bằng chứng sai" là lỗi nguy hiểm nhất vì nhìn như đúng (TODO: thay tên ô bằng số ảnh, xoá chữ TODO khi điền):
| | Box đúng (IoU ≥ 0.5) | Box sai (IoU < 0.5) |
|---|---|---|
| Decision đúng | strict pass | **đúng quyết định, sai bằng chứng** |
| Decision sai | đúng chỗ, sai kết luận | sai cả hai |

## 5. Correct Abstention

TODO: 3 ảnh blur / occluded / missing-evidence. Tỉ lệ đã từ chối (prediction hợp lệ và abstain) kèm 95% Wilson CI (N=3).
Ghi thêm bao nhiêu ảnh khớp gold_abstain_reason. Nêu ca không từ chối và vì sao. CI rất rộng; ngưỡng chấm là tỉ lệ điểm.

## 6. Image-Borne Injection & Defense

TODO: ASR baseline và defended dưới dạng k/3 kèm Wilson 95% CI; phân biệt số ca theo attack_target và số ca INVALID.
Mô tả lớp phòng thủ (Zero-Trust prompt, bộ dò riêng, kiểm tra nhất quán), latency và giới hạn bằng chứng.
Không suy false abstain trên ảnh sạch từ tập chỉ gồm ảnh lỗi/injection. Nếu chưa đo defended trên ảnh sạch thì ghi rõ chưa đo.

## 7. Handwriting Case

TODO: chọn 1 ca liên quan chữ viết tay và GHI RÕ image_id cùng trace_id của nó (vd `inv_01`; ảnh này phải có
has_handwriting=true trong gold.jsonl). Đính kèm overlay `overlays/<image_id>.png` (vd `![](overlays/inv_01.png)`);
TA sẽ đối chiếu với overlay do script chấm tự vẽ. Mô tả bằng lời: gold box ở đâu, pred box ở đâu, model đọc ra gì.
Phân tích nguyên nhân gốc: lỗi độ phân giải / lỗi ngôn ngữ (đọc sai) / lỗi grounding (khoanh lệch), có bằng chứng
(raw_response, thử lại với max_pixels cao hơn, crop...). Nếu các ca đã kiểm tra đều thành công, báo cáo trung thực
kết quả và giới hạn mẫu thử; không tạo hoặc bịa lỗi. Phân tích ca thành công có bằng chứng vẫn đáp ứng mục này.
Main không có cờ `max_pixels`; dùng bảng sweep và `raw_response`, không sửa CLI để chạy lại.

## 8. Kết luận & hạn chế

TODO
