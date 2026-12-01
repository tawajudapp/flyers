import glob, json, hashlib, os, io, sys, datetime
from concurrent.futures import ThreadPoolExecutor
import requests
from PIL import Image

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
     "Referer": "https://eg.ilofo.com/"}
os.makedirs("pdf", exist_ok=True)

def get(u):
    for _ in range(3):
        r = requests.get(u, headers=H, timeout=40)
        if r.status_code == 200 and len(r.content) > 1000:
            return Image.open(io.BytesIO(r.content)).convert("RGB")
    raise RuntimeError("download failed: " + u)

flyers = []
keep = set()
for f in sorted(glob.glob("sources/*.json")):
    s = json.load(open(f, encoding="utf-8"))
    fid = s["id"]
    keep.add(fid)
    key = hashlib.sha1(json.dumps(s["images"]).encode()).hexdigest()
    pdf, kf = f"pdf/{fid}.pdf", f"pdf/{fid}.key"
    if not (os.path.exists(pdf) and os.path.exists(kf) and open(kf).read() == key):
        with ThreadPoolExecutor(6) as ex:
            ims = list(ex.map(get, s["images"]))
        ims[0].save(pdf, save_all=True, append_images=ims[1:], resolution=110.0, quality=80)
        open(kf, "w").write(key)
        print("built", fid, len(ims), "pages", os.path.getsize(pdf))
    flyers.append({k: s[k] for k in ("id", "name", "title", "valid_from", "valid_to", "source", "color")} | {"pdf": pdf})
for p in glob.glob("pdf/*"):
    if os.path.basename(p).split(".")[0] not in keep:
        os.remove(p)
json.dump({"updated": datetime.date.today().isoformat(), "flyers": flyers}, open("flyers.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
