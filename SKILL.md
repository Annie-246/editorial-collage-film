---
name: editorial-collage-film
description: >-
  Dựng bằng code (Python + ffmpeg) một video dọc 9:16 dài, liền mạch theo style photomontage /
  editorial collage chỉ từ một kịch bản: ảnh stock thật tách nền ghép có chủ ý (chơi to–nhỏ, vật
  chạm nhau, cảnh nằm trong vật), nền màu nhận diện thương hiệu, chữ Anton trên mẩu giấy xé + chữ
  nhấn Playfair nghiêng (tự kiểm tra tương phản và vùng an toàn TikTok/Reels), một cú máy liên tục
  đi qua tấm bảng collage nên không có điểm cắt rời rạc. Dùng khi người dùng
  gửi kịch bản và nói "làm video collage", "photomontage", "editorial collage", "video cắt dán liền
  mạch", "dựng phim collage từ script", hoặc muốn sửa/render lại một phim đã dựng bằng skill này.
  Không dùng để animate một ảnh tĩnh có sẵn (đó là editorial-collage-motion).
---

# Editorial Collage Film

Kịch bản → **brainstorm bố cục từng shot** → dựng bằng code → MP4 9:16. Không dùng AI tạo ảnh/video.

Đọc trước:
- `references/composition.md` — bố cục có ý đồ (một câu hình, hero ≥50% có neo, item chạm hero, tương phản tỉ lệ, đường đọc, 3 lớp sâu, ≤6 item, chữ là khối hình).
- `references/motion-vox.md` — số đo chuyển động từ phim tài liệu giải thích của Vox (tư liệu, phỏng vấn, biểu đồ — KHÔNG phải photomontage). Chỉ tham khảo nhịp chữ/nhãn; không coi là luật chuyển động của style collage.
- `references/engine-api.md` — API `scripts/collage.py`.
- `references/morph-transitions.md` — Bridge/morph giữa các shot rời (chỉ dùng khi buộc phải chia shot; mặc định là một cú máy liên tục).
- `examples/film_journey.py` — mẫu hoàn chỉnh (3 cảnh, camera path, hệ chữ, vùng an toàn) để chép cấu trúc.
- `references/style-bible.md` — palette, texture (phần "print" là style giấy đơn sắc cũ, vẫn dùng được khi người dùng muốn).

## Đầu vào
- Bắt buộc: kịch bản.
- Màu nền: **chỉ màu nhận diện thương hiệu** (mặc định palette "Warm Print" trong style-bible; người dùng đưa palette thì thay `C.PAL`).
- Tuỳ chọn: voice-over (lấy mốc thời gian thật), thư mục dự án (mặc định `<cwd>/collage-film/<slug>/`).

## Bước 1 — Nhận kịch bản, chia beat
Lưu `script.txt`. Ước ~3.6 âm tiết/giây (có voice thì đo thật). Chia theo ý: 4–7s/shot. Ghi từ khoá của mỗi beat (1–3 chữ) — đó là ứng viên cho chữ lớn.

## Bước 2 — Brainstorm (`brainstorm.md`) — làm TRƯỚC khi tìm ảnh
Mỗi shot một mục, đủ các dòng:
- **Câu hình:** chủ–vị nhìn là hiểu ("sữa rót thành dấu hỏi trong ly").
- **Hero + neo:** vật gì, chiếm bao nhiêu khung, neo mép nào / đứng trên mặt nào.
- **Item phụ (≤5) và cách chạm hero:** rót vào, bắn ra, xoè quanh, đè lên…
- **Đường đọc:** từ đâu → hành động → hero → điểm dừng.
- **Chữ:** từ nào, cỡ, màu, khoá vào đâu (sau hero / sát mép), hiện lúc nào theo lời.
- **Chú thích (nếu cần):** nhãn chữ trên thanh màu hoặc bút dạ quang. KHÔNG vẽ nét tay bằng code (gạch chân, khoanh tròn, mũi tên, dấu hỏi vẽ, vạch âm thanh): nét đều tăm tắp, trông rẻ. Ký hiệu cần thì dùng glyph font đẹp (vd "?" Georgia đậm nghiêng) hoặc ảnh scan nét bút thật.
- **Nhịp:** liệt kê sự kiện theo giây (vật thả vào, item hiện, chữ, nét vẽ, giữ, chuyển cảnh).
- **Chuyển cảnh ra:** kiểu (lao vào vật / mống mắt / quét / đập chữ) và bridge.
Tự soát bằng mục 10 của composition.md. Kịch bản dài (>8 shot) hoặc người dùng muốn duyệt → đưa brainstorm cho họ xem trước khi dựng.

## Bước 3 — Ảnh
- `queries.txt` (`key | english query`, ưu tiên "… white background" cho vật) → `python scripts/find_photos.py assets queries.txt 8` (Pexels, cần `PEXELS_API_KEY` trong env hoặc `~/.claude/skills/.env`; `--source commons` cho ảnh cũ/public domain).
- Xem `assets/cand/_sheet_<key>.jpg`, chọn ảnh cùng ánh sáng/chất cho cùng một shot.
- Tách nền: `python scripts/cutout.py <src> assets/cut/<key>.png [--box x0,y0,x1,y1] [--model birefnet-portrait] [--keep-all] [--sky]` (`--keep-all` khi vật rời người, vd loa; `--sky` cho mây). Chạy tuần tự (model nặng RAM).
- Kiểm tra `python scripts/cutout_sheet.py assets/cut color`.
- Ghi `credits.txt` từ `meta.json`.

## Bước 4 — `film.py`
**Cấu trúc mặc định: MỘT shot dài `camera="path"` đi qua một tấm bảng collage** (không chia shot rời + mảng màu chuyển cảnh — cách đó tạo khung trống và đọc thành từng mảng rời rạc, người dùng chê "đơ").
- Dán các cảnh nối tiếp trên tấm bảng (vd mỗi cảnh cách nhau ~2100px theo trục y); mỗi cảnh một tờ giấy màu nhận diện (`s.shape(C.rect(...), màu, rough=8, rim=12)`) chồng mép xé lên tờ trước.
- Camera không bao giờ đứng: giữa các lần chuyển thì trôi tuyến tính (`s.cam.to("y", …, "linear")`, zoom 1.00→1.05); chuyển cảnh bằng `s.travel(t0, t0+1.1, y=…)` (S-curve, lùi ra giữa chừng, nghiêng nhẹ).
- Nối cảnh: để đồ vật vắt qua mép tờ giấy (đĩa đè lên tờ sau), cảnh sau bắt đầu chuyển động ~0.3s TRƯỚC khi camera tới.
- Chiều sâu: nền xa `depth=.7`, tiền cảnh `depth=1.12`.
- Đo độ đơ: tỉ lệ khung gần như đứng yên phải ≤15%, không đoạn đứng nào >1s (luật "đứng yên làm nền" của Vox cho ra 60% khung đứng — quá đơ cho reel).
Khung code (xem `examples/film_journey.py`):
- `f = C.Film(grain="static")`; `s = f.shot(<tổng dur>, <màu nền>, stepfps=0, jitter=0, camera="path")`.
- Ảnh: `s.photo(path, cx, cy, h, z=…, look="color", step=False)`; toạ độ cảnh n = toạ độ màn hình + offset y của cảnh đó.
- Vào cảnh: `drop()` cho vật thả, `appear()` cho item/chữ (110%→100%, không nảy), `label_in()` cho nhãn (mờ + khử nhoè); di chuyển lớn dùng ease `"whip"`/`"quart"`; vật bay theo đường cong (x `"quart"`, y `"expo"`).
- Chữ: `s.strip("CÂU CHÍNH", cx, cy, 110, "charcoal", "cream", rot=-2)` (Anton trên mẩu giấy xé) + `s.accent("chữ nhấn", cx, cy, 190, "red", rot=-3)` (Playfair nghiêng), `appear` đúng lúc lời đọc; mọi chữ trong `C.SAFE` (composition.md mục 9).
- Cảnh trong vật / vẽ lên bề mặt: layer `.clip(shape)` (shape `set("alpha", 0)` làm mặt nạ).
- Không vẽ nét tay bằng code (gạch chân, khoanh, mũi tên, vạch âm thanh).

## Bước 5 — Kiểm tra rồi render
- `render.py film.py --lint`: mọi lớp chữ phải nằm trong vùng an toàn mạng xã hội và đạt tương phản ≥3:1 với phần nằm ngay sau nó (đo thật). Chữ kem trên nền vàng ≈2:1 → luôn hỏng; chữ không đè lên ảnh sáng (mây, cốc trắng).
- `render.py film.py --stills t1,t2,…` ở giữa mỗi cảnh và giữa mỗi lần camera chuyển → **nhìn** theo composition.md mục 10 (phim nhiều shot rời thì thêm `--seams`, `--sheet`). Sửa trước khi render.
- Nháp: `render.py film.py -o draft.mp4` (không blur). Bản cuối: `--blur 3` (motion blur, chậm ~3×).
- SFX (nếu có): làm đúng luật SFX trong CLAUDE.md toàn cục.
- Còn thiếu thì nói rõ: âm thanh (nhạc nền + SFX) làm reel bớt "đơ" rất nhiều; ảnh sản phẩm nền trắng dễ trông "template" — ưu tiên ảnh có chất (cũ, có grain, cùng tông).
- Báo: đường dẫn MP4, kết quả `--lint`, danh sách cảnh (mốc + lời + câu hình), nguồn ảnh.
