# Morph Transitions — nối shot liền mạch bằng code

Phim không có điểm cắt. Khung cuối shot N **là** khung đầu shot N+1: cùng một `Bridge`
(đa giác + màu + seed mép xé + rim/shadow). Engine tắt mọi chuyển động nền (jitter, push-in,
bob) về 0 ở hai đầu mỗi shot qua `Shot.env`, nên seam trùng pixel. `render.py --seams` đo điều đó.

## Luật Bridge
1. Bridge là **một** đa giác đậm, đơn giản, ≥10% diện tích khung (hình nhỏ quá thì morph trông như cắt).
2. Ở cuối shot N chỉ còn bridge (và nền). Mọi layer khác `fade`/`exit` xong trước `dur - 0.15`.
3. Nền shot N+1 = nền shot N, **trừ** khi bridge là `field()` (tờ giấy phủ kín): khi đó nền
   shot N+1 = màu bridge (kiểu Bloom).
4. Shot N+1 mở bằng `morph_in(B, ...)`: layer bắt đầu đúng ở B rồi biến thành hình của shot mới.
5. Không để hai bridge liền nhau cùng hình cùng vị trí (chuyển cảnh sẽ "đứng").
6. Motif chữ ký (vd vòng tròn đỏ, vân tay) xuất hiện ở ≥1/3 điểm nối, mỗi lần một dạng.

## Kiểu morph (xoay vòng; không quá 2 lần liền một kiểu)
| Kiểu | Shot N (morph_out) | Shot N+1 (morph_in) |
| --- | --- | --- |
| Shape match | vật tròn nhỏ (chấm, nút, mặt đồng hồ) phình về B tròn | B co lại thành con mắt / miệng ly / con dấu |
| Silhouette | ảnh `flatten` thành bóng màu → `morph_out(B, sprite.contour(t))` | B thành mảng nền sau chủ thể mới, ảnh mới hiện lên |
| Bloom | một mảng (bong bóng, đèn, vết loang) phình thành `field()` | nền mới chính là màu đó, phần tử mới ráp lên |
| Portal | camera "chui" vào lỗ: morph_out từ lỗ nhỏ → hình lớn che khung | hình lớn co thành khung cửa / ô cửa sổ của cảnh mới |
| Fold | các lớp gom về một tờ giấy vuông có rim + shadow | tờ giấy mở ra (morph) thành phễu / bản đồ / nhãn |
| Line carry | dải `ribbon` (khói, dòng cà phê) kéo dọc khung | dải đó uốn thành đường cong rang / sợi chỉ / con đường |
| Stair/stack | bậc thang, chồng giấy dựng lên thành B nhiều cạnh | B thành bệ / bục / mái nhà |

## Mẫu code
```python
B = C.Bridge(C.circle(540, 960, 260), "red", seed=101)
# cuối shot N
s.clear_out(t_end - 1.3, .6)
s.morph_out(B, C.circle(760, 980, 40), "red", t_end - 1.2, t_end - .2)
# đầu shot N+1
s2.morph_in(B, C.blob(540, 1250, 520, seed=2), "yellow", .15, 1.1)

# silhouette: ảnh rút thành bóng rồi thành bridge
p.flatten(t0, t0 + .5, "charcoal")
s.morph_out(B2, p.contour(t0 + .5), "charcoal", t0 + .5, t0 + 1.4)
p.on(0, t0 + .55)
```
Lưu ý: `morph_out` dùng rim/shadow/seed của bridge — tạo hình xuất phát cùng màu với vật nó
thay thế để chỗ đổi layer không bị nháy.
