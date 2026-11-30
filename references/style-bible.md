# Style Bible — Editorial Collage

Phần style giữ từ brief gốc, đã bỏ mọi chi tiết thương hiệu. Áp cho mọi shot.

## Nhìn tổng thể
- Editorial collage đương đại, gốc từ in analog, bao bì giấy độc lập, poster tạp chí.
- Mỗi khung phải trông như một poster/editorial hoàn chỉnh, không phải scrapbook dở dang.
- Một ảnh cutout grayscale hoặc warm monochrome làm chủ thể lớn (55–80% khung), tách rõ khỏi nền.
- Nền giấy phẳng một màu + 1–2 mảng giấy hữu cơ lớn tương phản (cung tròn, vòm, vết loang, khối xé, bóng chủ thể, cửa sổ giấy bo tròn, đường đồng mức).
- Phụ kiện thưa nhưng có nghĩa, khoảng trống âm mạnh.
- Bố cục bất đối xứng, chồng lớp có chủ đích, tách rõ tiền – trung – hậu cảnh.
- Ưu tiên tròn, vòm, đường cong mềm, lặp kiểu vân tay/đường đồng mức; tránh hình học sắc kiểu tương lai.
- Bề mặt in xúc giác, không gradient số bóng bẩy.

## Palette mặc định "Warm Print" (chỉ dùng 6 màu này)
| Màu | HEX | Vai trò |
| --- | --- | --- |
| Turmeric yellow | #E0A52C | màu chủ đạo, nền hero, khối tiêu điểm |
| Paper cream | #F0E7D4 | nền chính, khoảng thở |
| Charcoal | #2B2722 | tương phản, nét, bóng, hình nhỏ |
| Fired brick red | #A4462A | nhấn có kiểm soát, con dấu, motif |
| Amber | #C7873A | nhấn ấm phụ, mảng chuyển |
| Dark brown | #3B342A | tối phụ, mềm hơn charcoal |

- Cream + vàng chiếm phần lớn; charcoal đỡ tương phản; đỏ gạch ít; amber và nâu là phụ.
- Ảnh grayscale/warm monochrome được phép, không ám màu lạ.
- Cấm: hồng nóng, magenta, xanh cobalt/ultramarine, xanh lục emerald, tím, neon, pastel, màu bạc/đục/xám chủ đạo, tương phản thấp.
- Đa dạng màu giữa các shot chỉ bằng cách đổi tỉ lệ/vị trí 6 màu, không thêm màu.
- Palette của người dùng thay thế bảng này 1-1 theo vai trò.
- Đừng làm mọi shot tối; giữ độ sáng cream/vàng. Chất cổ đến từ giấy, grain, halftone, lệch in, con dấu, mép tay — không từ việc giảm bão hoà.

## Texture (engine đã làm sẵn, chỉ cần dùng đúng)
- Ảnh: `s.photo(...)` tự in thành duotone `tone=(tối, sáng)` (mặc định charcoal→cream), tăng tương phản kiểu photocopy, trộn halftone (`halftone=0..1`), viền giấy cắt tay (`rim`), bản in lệch màu (`misreg`), bóng đổ mềm. Đổi tone theo nền: trên nền vàng/kem dùng charcoal→cream; muốn "chìm" vào nền thì tone gần màu nền (vd brown→amber).
- Mảng giấy: `s.shape(...)` có mép xé (`rough`), viền giấy trắng (`rim`), bóng (`shadow`), sợi giấy, `pattern="dots"` cho mảng halftone.
- Toàn khung: sợi giấy nền, grain nhấp nháy, đốm photocopy, jitter stop-motion 12fps, push-in nhẹ, parallax theo `depth`.
- Không thêm gradient mượt, glow, blur nền, bóng đổ dài, 3D, vector bóng bẩy, bối cảnh thật (phòng, phố, quán) — bối cảnh chỉ bằng mảnh cắt giản lược.

## Từ vựng phụ kiện collage (chọn theo nghĩa kịch bản)
mảnh đường vân tay/đồng mức, nhãn kraft xé, vết vòng tròn loang, dải khói/hơi, đường cong biểu đồ vẽ tay, mũi tên vẽ tay, con dấu ngày, mảnh bản đồ nhỏ, giấy ghi chú dán băng dính, vòng tròn contour, bóng nhân bản, cửa sổ giấy méo, sợi bố, mảnh ảnh xé, khung tem. Mỗi phần tử phải làm rõ ý/cảm xúc/hành động của beat, không trang trí suông. Bối cảnh (phòng, phố, ruộng, xưởng) chỉ thể hiện bằng mảnh cắt giản lược, không dựng cảnh thật.

## Chủ thể — dùng đúng việc
- Chân dung: danh tính, niềm tin, ký ức, mệt mỏi, mong chờ, kết nối.
- Bàn tay riêng lẻ: chọn lựa, chăm chút, kỹ năng, kiên nhẫn, trao đổi, làm nghề.
- Vật / hình tượng: vòng tròn, cửa, vòm, cân, bản đồ, lớp xé, bóng nhân bản làm ẩn dụ.

## Chuyển động trong shot
Ba tầng, so le, không bao giờ cùng chạy một lúc:
- **Primary (đúng 1):** hành động mang ý chính — chọn, rót, mở, lần theo, hé lộ, ngửi, nếm, trao, sưởi, nối, chờ, đóng dấu, gấp, mở gấp, biến đổi, so sánh, mang.
- **Secondary (4–6):** đường nét tự vẽ, nhãn giấy trượt vào, vật lăn vào chỗ, dải khói mở ra, vòng tròn loang giãn, đường cong vẽ lên, con dấu ấn xuống, ảnh xé ráp lại, mũi tên được vẽ, băng dính cố định lớp, bóng nhân bản tách ra.
- **Ambient (≥2):** paper jitter nhẹ, khói trôi chậm, grain flicker, micro parallax, camera push-in chậm, lớp "thở", halftone pulse, bóng dịch khẽ, frame stepping 12fps, lệch màu in nhẹ.

Lắp ráp đa hướng: ≥1 phần tử vào từ trái/phải, ≥1 phần tử khác từ trên/dưới, ≥1 phần tử nữa trôi/xoay/đóng dấu/trượt chéo. Không vào cùng kiểu, cùng lúc. Kiểu vào: slide-in, drop-in, rise-up, diagonal drift, stamp-in, tape-on, torn-paper reveal, mask wipe, rotating entrance, scale overshoot, layered echo, hand-drawn reveal, paper-puppet pose switch, unfolding, pouring reveal, line tracing.

Dòng thời gian trong shot: **morph vào → dựng (lớp phụ vào so le) → hành động chính → phản ứng → lắng → morph ra**.

Cảm giác: cẩn thận, ấm, thủ công, như người đang xếp poster bằng tay — không hỗn loạn, không hài, không đàn hồi, không giật. Không làm biến dạng mặt/cơ thể trong ảnh cutout; ưu tiên paper-puppet, đổi tư thế, tịnh tiến lớp, xoay, scale, mask, gấp, vẽ nét, parallax.

## Đa dạng giữa các shot
- Khung: extreme crop, chân dung đầu-vai, nghiêng, sau lưng, nửa người, toàn thân, tay riêng, mắt riêng, macro vật thể, vật thể đơn, người tí hon, kết hợp siêu thực người-vật.
- Vị trí: giữa, một phần ba dưới, sát trái, sát phải, đang bước vào khung, bị cắt một phần, lơ lửng gần đỉnh, giữa khoảng trống lớn.
- Mảng hữu cơ: vòng vân tay, bán nguyệt, vòm, khối xé, bóng vật thể, sóng khói, cổng giấy, vết loang, cửa sổ bo tròn, lớp đồng mức.
- Luân phiên shot người – vật – quy trình – nguồn gốc – ẩn dụ.

## Chữ & logo
- Không chữ phụ đề, tiêu đề lớn, watermark, đoạn chữ dài trong ảnh.
- Nhãn giấy xé nhỏ được 1–4 từ khi thật cần, trông như in/gõ/đóng dấu/viết tay/dán, không overlay số.
- Không vẽ/nhái/biến tấu logo. Chừa vùng logo-safe trống khi cần, logo thật đặt ở hậu kỳ, không hiệu ứng lên logo.

## Cấm
- Không glossy 3D, packshot thương mại, vector doanh nghiệp, thời trang xa xỉ, UI tương lai, cyberpunk, màu nước, vẽ số mượt, hoạt hình, clay, nhựa.
- Không ảnh màu gốc chưa in lại (mọi ảnh đi qua `photo_sprite`).
- Không chồng quá 10 phần tử chuyển động cùng lúc; không để hai hành động chính tranh nhau.
- Không cắt cứng giữa shot; không fade đen.
