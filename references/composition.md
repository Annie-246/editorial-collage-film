# Composition — sắp xếp item có ý đồ

Rút từ các mẫu photomontage / editorial collage (Pinterest: ly cà phê có sa mạc bên trong, ly cà phê đá trên đồi cát, barista trên mảng màu, chân dung cắt lưới). Áp cho từng khung giữa shot (khung "đẹp nhất" mà người xem dừng lại nhìn).

## 1. Một câu hình
Mỗi shot = một câu chủ–vị nhìn là hiểu: "sữa rót thành dấu hỏi trong ly", "loa hét ra toàn cốc giống nhau", "người leo thang lên ly cà phê". Viết câu này trước. Item nào không phục vụ câu này thì bỏ.

## 2. Hero ≥ 50% và được neo
- Một vật chính chiếm 50–80% chiều rộng khung.
- Neo vào **mép khung** (bị cắt ở đáy/cạnh) hoặc **đứng trên mặt đất** (dải cát, mặt bàn, đường chân trời). Không để hero lơ lửng giữa khung.
- Hero nằm lệch: đáy hoặc một nửa khung; nửa còn lại là chỗ cho hành động / chữ.

## 3. Mọi item phụ phải CHẠM hero
Logic của collage nằm ở tiếp xúc: rót vào, leo lên, nhảy xuống, nhìn vào, chui ra, đè lên. Item đứng riêng một chỗ = rối. Kiểm tra: kẻ đường nối mỗi item tới hero — mỗi item phải có một hành động hướng vào hero.

## 4. Tương phản tỉ lệ, không đồ "cỡ vừa"
Hero rất to, item phụ rất nhỏ (×5–×20) hoặc rất to bị cắt ở mép (tiền cảnh). Tránh nhiều món cùng cỡ đặt cạnh nhau — đó là nguồn rối số một (vd tháp đồ toàn món cỡ bằng nhau).

## 5. Đường đọc
Mắt đi theo một đường chéo hoặc chữ S: từ góc trên (nguồn: chai rót, đèn, loa) → hành động (dòng chảy, vệt bay) → hero → điểm dừng. Item đặt dọc đường này và **chỉ hướng** về hero.

## 6. Ba lớp sâu
- Sau: nền phẳng màu thương hiệu (≥30% khung là khoảng trống) + 1 lớp xa (mây, đồi, chân trời) — trôi chậm (depth .3–.5).
- Giữa: hero.
- Trước: 1 mảnh lớn bị cắt ở góc (vai người, mép rèm, đĩa) — trôi nhanh hơn (depth 1.2), tạo chiều sâu.
Chồng lớp có chủ đích: mây đè sau vành ly, chữ bị hero che một phần.

## 7. Số lượng
3–6 item / khung, gồm cả chữ. Lặp lại chỉ khi lặp là ý nghĩa (cốc giống hệt nhau = "chung chung") — khi lặp thì xếp **ngay hàng thẳng lối** (lưới, hàng) để đọc thành một khối, không rải ngẫu nhiên.

## 8. Màu
Nền = màu nhận diện (vàng, kem, đỏ gạch, nâu…). Ảnh giữ màu thật, chỉnh chung một tông. Một màu nhấn tương phản (thường từ chính ảnh: chai xanh, dòng sốt đỏ). Không thêm màu đồ hoạ ngoài palette.

## 9. Chữ — hệ chữ editorial
- **Vùng an toàn mạng xã hội** (TikTok/Reels/Shorts che UI): mọi chữ và phần chính của hero nằm trong `C.SAFE` = x 80–940, y 250–1500. Trên cùng ~250px (thanh trạng thái), dưới ~420px (caption, nhạc), mép phải ~140px (nút like/comment) bị che. `render.py --lint` kiểm tra cả vùng này.
- **Cặp chữ:** dòng chính = `s.strip(...)` chữ Anton IN HOA trên mẩu giấy xé (kem/than/vàng/đỏ), cỡ 100–130, nghiêng ±2–3°; chữ nhấn cảm xúc = `s.accent(...)` Playfair Display đậm nghiêng chữ thường, cỡ 150–210, chồng lên góc mẩu giấy, nghiêng ngược chiều. Chữ phụ nhỏ: Be Vietnam Pro (`C.SUB_FONT`). Không dùng font hệ thống (Bahnschrift, Arial…).
- Một khối chữ / cảnh: mẩu giấy + chữ nhấn = một cụm, đặt nửa trên vùng an toàn, chồng lên hoặc sát hero — không lơ lửng tách rời.
- Màu chữ đạt tương phản ≥3:1 với nền ngay sau nó (`--lint`); chữ trên mẩu giấy thì tương phản với mẩu giấy. Kem trên vàng ≈2:1, cấm.
- Không vẽ ký hiệu bằng nét code; ký hiệu dùng glyph font (vd "?" Georgia đậm nghiêng).

## 10. Kiểm tra trước khi render (nhìn sheet)
- Che hết item phụ: hero một mình có đọc được câu hình không?
- Có món nào không chạm ai không? → bỏ hoặc cho chạm.
- Có 2 món cùng cỡ cạnh nhau không? → đổi tỉ lệ.
- Chữ có bị lơ lửng không? → khoá vào hero / mép.
- Nheo mắt: có thấy một khối sáng–tối rõ không, hay lấm tấm đều khắp khung (= rối)?
