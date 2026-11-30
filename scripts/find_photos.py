"""Search stock photos and save numbered contact sheets to pick from.

  python find_photos.py <assets_dir> queries.txt [n=12] [--source pexels|commons]

queries.txt holds one `key | english query` per line. For each key this writes
<assets_dir>/cand/<key>/<i>.jpg, meta.json (author, license, source page) and
<assets_dir>/cand/_sheet_<key>.jpg with numbered thumbnails.

pexels (default): free for commercial use, best for people / food / objects. Needs
PEXELS_API_KEY in the environment or in ~/.claude/skills/.env.
commons: Wikimedia Commons, best for vintage / public-domain photos, engravings, statues.
"""
import argparse
import concurrent.futures as cf
import io
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw

UA = {"User-Agent": "collage-film/1.0 (video research tool)"}


def get(url, headers=None, timeout=40):
    for k in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={**UA, **(headers or {})}), timeout=timeout).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == 5:
                raise
            time.sleep(4 * (k + 1))


def pexels_key():
    k = os.getenv("PEXELS_API_KEY")
    env = os.path.expanduser("~/.claude/skills/.env")
    if not k and os.path.exists(env):
        for line in open(env, encoding="utf-8"):
            if line.startswith("PEXELS_API_KEY="):
                k = line.split("=", 1)[1].strip()
    if not k:
        raise SystemExit("PEXELS_API_KEY missing (env or ~/.claude/skills/.env)")
    return k


def pexels(q, n):
    url = "https://api.pexels.com/v1/search?" + urllib.parse.urlencode({"query": q, "per_page": n})
    for p in json.loads(get(url, {"Authorization": pexels_key()})).get("photos", []):
        yield p["src"]["large2x"], {"title": p.get("alt"), "license": "Pexels License", "artist": p.get("photographer"), "page": p.get("url")}


def commons(q, n):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrsearch": f"{q} filetype:bitmap",
        "gsrnamespace": 6, "gsrlimit": n * 2, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1400})
    pages = sorted(json.loads(get(url)).get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    for p in pages:
        ii = p["imageinfo"][0]
        src = ii.get("thumburl", ii["url"])
        if not src.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png")) or ii.get("height", 0) < 600:
            continue
        md = ii.get("extmetadata", {})
        yield src, {"title": p["title"], "license": md.get("LicenseShortName", {}).get("value"),
                    "artist": md.get("Artist", {}).get("value"), "page": ii.get("descriptionurl")}


def search(root, key, q, n, source):
    out = os.path.join(root, "cand", key)
    if os.path.exists(os.path.join(root, "cand", f"_sheet_{key}.jpg")):
        return key, "cached"
    os.makedirs(out, exist_ok=True)
    meta, thumbs = [], []
    for src, m in (pexels if source == "pexels" else commons)(q, n):
        if len(thumbs) >= n:
            break
        try:
            im = Image.open(io.BytesIO(get(src))).convert("RGB")
        except Exception:
            continue
        i = len(thumbs)
        im.save(os.path.join(out, f"{i}.jpg"), quality=92)
        meta.append({"i": i, "source": source, **m})
        t = im.copy()
        t.thumbnail((300, 300))
        thumbs.append(t)
    json.dump(meta, open(os.path.join(out, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if thumbs:
        sheet = Image.new("RGB", (4 * 310, ((len(thumbs) + 3) // 4) * 330), "black")
        dr = ImageDraw.Draw(sheet)
        for i, t in enumerate(thumbs):
            x, y = (i % 4) * 310, (i // 4) * 330
            sheet.paste(t, (x + 5, y + 5))
            dr.text((x + 8, y + 310), f"{key} #{i}", fill="yellow")
        sheet.save(os.path.join(root, "cand", f"_sheet_{key}.jpg"), quality=85)
    return key, len(thumbs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("queries")
    ap.add_argument("n", nargs="?", type=int, default=12)
    ap.add_argument("--source", default="pexels", choices=["pexels", "commons"])
    a = ap.parse_args()
    jobs = []
    for line in open(a.queries, encoding="utf-8"):
        if "|" in line:
            k, q = (s.strip() for s in line.split("|", 1))
            jobs.append((k, q))
    with cf.ThreadPoolExecutor(4 if a.source == "pexels" else 2) as ex:
        futs = [ex.submit(search, a.root, k, q, a.n, a.source) for k, q in jobs]
        for f in cf.as_completed(futs):
            try:
                print(*f.result(), flush=True)
            except Exception as e:
                print("fail", e, flush=True)


if __name__ == "__main__":
    main()
