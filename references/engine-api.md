# Engine API — scripts/collage.py

Khung 1080×1920, toạ độ pixel, gốc trên-trái. Màu: tên trong palette (`"yellow" "cream" "charcoal" "red" "amber" "brown"`) hoặc tuple RGB. Đổi palette thương hiệu: sửa `C.PAL` ở đầu film.py (giữ tên vai trò).

## Khung film.py
```python
import os, sys, math
sys.path.insert(0, os.path.expanduser("~/.claude/skills/editorial-collage-film/scripts"))
import collage as C
HERE = os.path.dirname(os.path.abspath(__file__))
def P(key): return os.path.join(HERE, "assets", "cut", f"{key}.png")

B1 = C.Bridge(C.circle(540, 960, 260), "red", seed=101)   # khai báo mọi bridge ở đầu

def build():
    f = C.Film()
    s = f.shot(5.0, "cream")          # dur giây, màu nền; push=.035 jitter=1.6 ramp=.45
    ...
    return f
```

## Hình học (trả về đa giác N=256 điểm, morph được với nhau)
`circle(cx,cy,r)` · `ellipse(cx,cy,rx,ry,rot)` · `rect(x0,y0,x1,y1)` · `field()` (phủ kín khung) ·
`arch(cx,bottom,w,h)` · `semicircle(cx,cy,r,up=True)` · `blob(cx,cy,r,seed,amt)` ·
`star(cx,cy,r1,r2,k)` · `ribbon(path,w0,w1)` (dải cong: khói, dòng nước, đường rang) · `poly(points)`.

## Layer
| Tạo | Ghi chú |
| --- | --- |
| `s.shape(pts, color, z, rim=0, shadow=True, rough=3, seed, pattern=None, depth=1)` | giấy xé; `rim` = viền giấy trắng px; `pattern="dots"` halftone |
| `s.photo(path, cx, cy, h, z, tone=("charcoal","cream"), halftone=.5, contrast=1.35, rim=10, flip=False, misreg="amber")` | cutout PNG → bản in collage, cao `h` px, tâm (cx,cy) |
| `s.photo(path, cx, cy, h, z, look="color", sat=.9, flip=False)` | photomontage: ảnh màu thật, chỉnh tông ấm kiểu ảnh cũ, bóng mềm, không viền |
| `layer.clip(shape)` | chỉ hiện layer bên trong `shape` (vd vẽ lên mặt cà phê, cảnh nằm trong ly); shape có thể `set("alpha", 0)` để ẩn mà vẫn làm mặt nạ |
| `s.shape(..., blend="multiply")` | in đè (overprint) lên các lớp bên dưới |
| `s.text(str, cx, cy, size, color, z, font=None)` | font viết tay mặc định (có dấu tiếng Việt); `font="C:/Windows/Fonts/georgiab.ttf"` cho số/serif |
| `s.bean(cx, cy, length, color="brown", z)` | hạt cà phê vẽ |
| `s.line(pts, color, width, dash=0, arrow=0, closed=False, smooth=True, z)` | nét tay; `drawon` để tự vẽ |
| `s.rings(cx, cy, r0, gap, n, color, width, squash, z)` | vòng vân tay/đồng mức (list Line) |

`z` càng lớn càng ở trên. `depth` < 1 cho lớp nền (parallax với push-in). `step=False` để bỏ nhịp 12fps cho layer đó.

## Chữ, chú thích (Vox)
- `s.title(["DÒNG 1", "DÒNG 2"], x, y, size, color, z, align="left|center|right")` → list sprite từng từ (font `C.DISPLAY_FONT` = Bahnschrift Bold Condensed, có dấu tiếng Việt).
- `s.text(str, cx, cy, size, color, font=None)`; nhãn có thanh nền: `s.sprite(lambda: C.text_sprite("NHÃN", 60, "cream", font=C.DISPLAY_FONT, bar="red"), cx, cy)`.
- `s.highlight(x0, y0, x1, y1, t0, dur, color="yellow")` — bút dạ quang multiply, mép chạy trái→phải nhích theo stepfps.
- Nét bút đỏ: `s.line(pts, color="red", width=12, wobble=2).drawon(t, 8/30)`.

## Shot / Film options
- `C.Film(grain="anim"|"static"|"off")` — Vox: `"static"`.
- `f.shot(dur, bg, stepfps=15, jitter=0, camera="drift", push=.03)` — stepfps=0 cho mọi thứ mượt; camera "drift" đẩy vào tuyến tính không dừng (bridge đứng ngoài camera nên seam vẫn khớp); "breathe" là kiểu cũ.
- `s.breathe(amp, rot, skip)` — trôi nhẹ ngẫu nhiên (không dùng cho style Vox; Vox chỉ trôi tuyến tính qua camera).

## Camera path (mặc định cho phim)
- `s = f.shot(dur, bg, stepfps=0, jitter=0, camera="path")`; `s.cam` là một layer: `x, y` = độ lệch tâm màn hình khỏi (540, 960) trên tấm bảng, `scale` = zoom, `rot` = độ.
- `s.travel(t0, t1, y=…, x=…, dip=.84, tilt=1.5)` — chuyển cảnh liền mạch.
- `depth` của layer = parallax (1 trên bảng, <1 xa, 0 dính màn hình). Ảnh tự dựng lại nét hơn khi camera zoom vào.

## Chuyển động (mọi hàm trả về layer để nối chuỗi)
- Vox: `appear(t0, settle=.83, s0=1.10)` hiện cứng 110%→100% · `drop(t0)` vật thả 110% −2° → lắng · `label_in(t0)` mờ + khử nhoè 0.37s · thuộc tính `blur`.
- Ease thêm: `quart` (ease-out quart, logo/hero dock), `smooth` (smoothstep), `hl` (bút dạ quang), `whip` (lia/quét lớn: tăng tốc 25% rồi giảm), `expo`, `spring` (không dùng cho Vox).
- `enter(side, t0, dur=.7, ease="back")`: side ∈ left right top bottom tl tr bl br.
- `exit(side, t0, dur)` · `stamp(t0)` (đóng dấu 1.7→1) · `pop(t0)` (0→1 overshoot) · `fade(t0, dur, v)` · `drawon(t0, dur)` (Line).
- `to(prop, t0, t1, v, ease, v0=None)`: prop ∈ x y (độ lệch px) scale rot alpha draw flat. `set(prop, v)` đặt giá trị đầu.
- `bob(prop, amp, period, phase)`: dao động ambient, tự về 0 ở seam.
- `on(t0, t1)`: chỉ hiện trong khoảng.
- Shape: `morph(t0, t1, pts)`, `recolor(t0, t1, color)`.
- Sprite: `flatten(t0, t1, color)` (rút thành bóng màu), `contour(t)` (đường viền theo khung hình tại t).
- Ease: linear in out inout back step.

## Seam
- `s.clear_out(t0, dur, keep=(...))`: mờ mọi layer trừ `keep`.
- `s.morph_out(B, from_pts, from_color, t0, t1, z=90)`: tạo layer kiểu B, morph về B.
- `s.morph_in(B, to_pts, to_color, t0, t1, z=0)`: mở shot bằng B rồi morph đi.
- Một layer tạo bằng `morph_in` có thể `morph` tiếp về bridge kế nếu bridge kế dùng cùng `seed/rim/shadow/rough`.
- `Shot.env(t)` = 0 ở hai đầu shot: jitter, push-in, bob đều tắt ở seam.

## Công thức hay dùng
```python
# chủ thể rút thành bóng rồi thành bridge (Silhouette)
p.flatten(3.5, 3.95, "charcoal").on(0, 4.0)
s.morph_out(B, p.contour(3.95), "charcoal", 3.95, 4.8)

# ảnh hiện ra từ bóng (đầu shot sau)
p.set("alpha", 0).fade(.25, .3, 1).to("flat", .3, 1.0, 0, v0=1)

# chìm vào nền (mất tương phản)
p.flat_color = C.rgb("amber"); p.to("flat", 1.4, 3.8, 1.0)

# đóng dấu xuống rồi nhấc lên
st.to("y", 1.1, 1.4, 360, "in").to("y", 1.55, 2.0, -900)

# trang lịch xé: nhóm layer chung tween
for l in [page] + marks: l.to("y", t, t+.7, 1400, "in"); l.to("rot", t, t+.7, 30, "in")
```

## Render
```
python render.py film.py --seams --out-dir check            # seam OK < 2/255
python render.py film.py --stills 2.5,7.9 --out-dir check   # giây toàn cục
python render.py film.py --shots 4-5 --fps 15 -o check/s4.mp4
python render.py film.py -o out.mp4 --audio vo.mp3
```
`Film.starts()` cho mốc bắt đầu từng shot (dùng để tính stills / khớp voice).
