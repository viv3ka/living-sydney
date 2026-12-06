#!/usr/bin/env python3
"""Measure autumn colour, and how much of a crown its blossom covers, from photographs.

    python3 -I tools/nature/trees/photos.py --cache DIR

Reads photos.json (Wikimedia Commons files chosen by hand, each looked at, with an optional crop to the crown), asks Commons
for each file's own licence field and keeps only CC0, public domain, CC BY or CC BY-SA (no NonCommercial or NoDerivatives;
ShareAlike since 6 December 2026, when Viveka allowed it, a colour measured from such a photograph being shared under its terms),
downloads a 640-pixel thumbnail into DIR/photos/, and measures it: the mean colour, in linear light, of the pixels that are
leaf-coloured in autumn and in light (hue from red through yellow, saturation at least 0.3, value from 0.5 to 0.97), so
that sky, bark, grass, shade and still-green leaves are left out. A species' colour is the per-channel median of its photographs' colours.
Writes DIR/photos/measured.json, which build.py reads.

A photograph marked "use": "show" in photos.json is of a whole tree in flower. For it photos.py counts, inside the crop, the
leaf pixels (green: the hue range, saturation and value in rules.json show.photo) and makes a histogram by hue, in 5-degree
bins, of the saturated pixels that are not leaf. It writes them to DIR/photos/measured_show.json; build.py then counts as
blossom the bins near the row's own flower colour, so the measurement and the table's colour cannot drift apart.

A photograph marked "use": "flower" shows a tree's flowers, close or on the crown, for a species whose flower colour no text
source gives. Inside the crop photos.py takes the pixels that are not leaf, saturated and in light (rules.json
flower_photo), finds the window of hues, flower_photo.window degrees wide, that holds the most of them, and keeps the mean
colour, in linear light, of the pixels in that window. It writes them to DIR/photos/measured_flower.json; build.py takes a
species' colour as the per-channel median of at least three photographs whose windows agree.
A photograph marked "use": "foliage" is of a tree's crown in daylight, in leaf. Inside the crop photos.py takes the leaf
pixels (rules.json foliage_photo: hue, saturation and value), keeps the lit half of them by luminance, and measures their
mean colour in linear light: how the canopy looks from a distance where the light falls on it. It writes them to
DIR/photos/measured_foliage.json, with a taxon's colour as the per-channel median of its photographs'.
Needs Pillow and NumPy (tools/bake/requirements.txt has both).
"""
import argparse, html, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHOW = json.load(open(os.path.join(HERE, "rules.json")))["show"]["photo"]
FLOWER = json.load(open(os.path.join(HERE, "rules.json")))["flower_photo"]
FOL = json.load(open(os.path.join(HERE, "rules.json")))["foliage_photo"]
UA = {"User-Agent": "living-city-trees/0.1"}
API = "https://commons.wikimedia.org/w/api.php"
ALLOWED = ("CC0", "Public domain", "CC BY 1.0", "CC BY 2.0", "CC BY 2.5", "CC BY 3.0", "CC BY 4.0",
           "CC BY-SA 2.0", "CC BY-SA 2.5", "CC BY-SA 3.0", "CC BY-SA 4.0")   # ShareAlike: Viveka, 6 December 2026
HUE = (330.0, 70.0)      # degrees: from crimson through red and orange to yellow, wrapping through 0
# leaves in light: shaded leaves and brown twigs (dark) and glare (near white) are left out, so that a measured colour is
# a lit leaf's, as the palette's named colours are
SAT, VMIN, VMAX, MIN_SHARE = 0.30, 0.50, 0.97, 0.03


def get(url, tries=5):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < tries - 1: time.sleep(30 * (i + 1)); continue
            raise


def lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def gam(a):
    return np.where(a <= 0.0031308, 12.92 * a, 1.055 * a ** (1 / 2.4) - 0.055)


def measure(path, crop):
    im = Image.open(path).convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    a = np.asarray(im).astype(np.float64) / 255
    hsv = np.asarray(im.convert("HSV")).astype(np.float64)
    hue, sat, val = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    keep = ((hue >= HUE[0]) | (hue <= HUE[1])) & (sat >= SAT) & (val >= VMIN) & (val <= VMAX)
    share = float(keep.mean())
    if share < MIN_SHARE: return None, share
    m = gam(lin(a[keep]).mean(axis=0))
    return "#" + "".join(f"{int(round(x * 255)):02x}" for x in m), share


def artist(m):
    """The author as the file page names them, without the wiki's own links."""
    return re.sub(r"\s*\(talk\s*·\s*contribs\)", "", m.get("artist", "")).strip()


def measure_show(path, crop):
    """Leaf pixels, and a 72-bin hue histogram of the saturated pixels that are not leaf, inside the crop."""
    im = Image.open(path).convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    hsv = np.asarray(im.convert("HSV")).astype(np.float64)
    hue, sat, val = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    leaf = (hue >= SHOW["leaf_hue"][0]) & (hue <= SHOW["leaf_hue"][1]) & (sat >= SHOW["leaf_min_s"]) & (val >= SHOW["leaf_min_v"])
    rest = ~leaf & (sat >= SHOW["blossom_min_s"]) & (val >= SHOW["blossom_min_v"])
    hist = np.bincount((hue[rest] // 5).astype(int) % 72, minlength=72)
    return int(leaf.sum()), [int(x) for x in hist], int(hue.size)


def measure_flower(path, crop):
    """The mean colour of the commonest window of hues among the saturated, lit pixels that are not leaf, inside the crop:
    (hex, the window's centre in degrees, its share of the pixels)."""
    im = Image.open(path).convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    a = np.asarray(im).astype(np.float64) / 255
    hsv = np.asarray(im.convert("HSV")).astype(np.float64)
    hue, sat, val = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    leaf = (hue >= SHOW["leaf_hue"][0]) & (hue <= SHOW["leaf_hue"][1]) & (sat >= SHOW["leaf_min_s"]) & (val >= SHOW["leaf_min_v"])
    cand = ~leaf & (sat >= FLOWER["min_s"]) & (val >= FLOWER["min_v"]) & (val <= FLOWER["max_v"])
    hist = np.bincount(hue[cand].astype(int) % 360, minlength=360)
    w = FLOWER["window"]
    win = np.array([hist[[(c + d) % 360 for d in range(-(w // 2), w // 2 + 1)]].sum() for c in range(360)])
    c = int(win.argmax())
    d = np.abs((hue - c + 180) % 360 - 180)
    keep = cand & (d <= w / 2)
    share = float(keep.mean())
    if share < FLOWER["min_share"]: return None, c, share
    m = gam(lin(a[keep]).mean(axis=0))
    return "#" + "".join(f"{int(round(x * 255)):02x}" for x in m), c, share


def measure_foliage(path, crop):
    """The mean colour, in linear light, of the lit leaf pixels inside the crop: (hex or None, leaf share, lit share)."""
    im = Image.open(path).convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    a = np.asarray(im).astype(np.float64) / 255
    hsv = np.asarray(im.convert("HSV")).astype(np.float64)
    hue, sat, val = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    leaf = (hue >= FOL["hue"][0]) & (hue <= FOL["hue"][1]) & (sat >= FOL["min_s"]) & (val >= FOL["min_v"]) & (val <= FOL["max_v"])
    share = float(leaf.mean())
    if share < FOL["min_share"]: return None, share, 0.0
    L = lin(a)
    Y = L @ np.array([0.2126, 0.7152, 0.0722])
    lit = leaf & (Y >= np.quantile(Y[leaf], FOL["lit_quantile"]))
    m = gam(L[lit].mean(axis=0))
    return "#" + "".join(f"{int(round(x * 255)):02x}" for x in m), share, float(lit.mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    a = ap.parse_args()
    out_dir = os.path.join(a.cache, "photos")
    os.makedirs(out_dir, exist_ok=True)
    meta_path = os.path.join(out_dir, "meta.json")
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    measured, shown, flowers, foliage = {}, {}, {}, {}
    for p in json.load(open(os.path.join(HERE, "photos.json"))):
        f = p["file"]
        if f not in meta or "artist" not in meta[f]:
            q = {"action": "query", "titles": "File:" + f, "prop": "imageinfo", "iiprop": "url|extmetadata|size",
                 "iiurlwidth": 640, "iiextmetadatafilter": "LicenseShortName|LicenseUrl|Artist|DateTimeOriginal", "format": "json", "formatversion": 2}
            d = json.loads(get(API + "?" + urllib.parse.urlencode(q)))
            ii = d["query"]["pages"][0]["imageinfo"][0]
            em = ii.get("extmetadata", {})
            meta[f] = {"licence": em.get("LicenseShortName", {}).get("value", ""), "licence_url": em.get("LicenseUrl", {}).get("value", ""),
                       "artist": html.unescape(re.sub(r"<[^>]+>", "", em.get("Artist", {}).get("value", ""))).strip(),
                       "page": ii.get("descriptionurl"), "thumb": ii.get("thumburl"), "date": em.get("DateTimeOriginal", {}).get("value", "")}
            json.dump(meta, open(meta_path, "w"), indent=1)
            time.sleep(5)
        if p.get("use") == "foliage" and "thumb500" not in meta[f]:
            q = {"action": "query", "titles": "File:" + f, "prop": "imageinfo", "iiprop": "url", "iiurlwidth": FOL["width"],
                 "format": "json", "formatversion": 2}
            meta[f]["thumb500"] = json.loads(get(API + "?" + urllib.parse.urlencode(q)))["query"]["pages"][0]["imageinfo"][0]["thumburl"]
            json.dump(meta, open(meta_path, "w"), indent=1)
            time.sleep(2)
        m = meta[f]
        lic = m["licence"]
        if not any(lic.startswith(x) for x in ALLOWED) or any(x in lic for x in ("NC", "ND")):
            print("SKIP (licence)", lic, f); continue
        local = os.path.join(out_dir, p["key"], f.replace("/", "_"))
        if not os.path.exists(local):
            os.makedirs(os.path.dirname(local), exist_ok=True)
            open(local, "wb").write(get(m["thumb500"] if p.get("use") == "foliage" else m["thumb"]))
            time.sleep(5)
        if p.get("use") == "show":
            leaf, hist, n = measure_show(local, p.get("crop"))
            print(f"{p['key']:28} show: leaf {leaf / n:5.1%}, other saturated {sum(hist) / n:5.1%} {lic:10} {f}", flush=True)
            shown.setdefault(p["key"], {"photos": []})["photos"].append({"file": f, "licence": lic, "artist": artist(m), "page": m["page"],
                                                                      "crop": p.get("crop"), "pixels": n, "leaf": leaf, "hue_hist": hist})
            continue
        if p.get("use") == "flower":
            col, centre, share = measure_flower(local, p.get("crop"))
            print(f"{p['key']:28} flower {col or '-':8} hue {centre:3d} {share:5.1%} {lic:10} {f}", flush=True)
            if col:
                flowers.setdefault(p["key"], {"photos": []})["photos"].append({"file": f, "licence": lic, "artist": artist(m), "page": m["page"],
                                                                            "colour": col, "hue": centre, "share": round(share, 3), "crop": p.get("crop")})
            continue
        if p.get("use") == "foliage":
            col, share, lit = measure_foliage(local, p.get("crop"))
            print(f"{p['key']:28} foliage {col or '-':8} leaf {share:5.1%} {lic:10} {f}", flush=True)
            if col:
                foliage.setdefault(p["key"], {"photos": []})["photos"].append({"file": f, "licence": lic, "artist": artist(m), "page": m["page"],
                                                                            "date": m.get("date", ""), "colour": col, "leaf": round(share, 3),
                                                                            "lit": round(lit, 3), "crop": p.get("crop")})
            continue
        col, share = measure(local, p.get("crop"))
        print(f"{p['key']:28} {col or '-':8} {share:5.1%} {lic:10} {f}", flush=True)
        if col:
            measured.setdefault(p["key"], {"photos": []})["photos"].append({"file": f, "licence": lic, "artist": artist(m), "page": m["page"],
                                                                         "colour": col, "share": round(share, 3), "crop": p.get("crop")})
    for k, v in measured.items():
        cs = np.array([[int(x["colour"][i:i + 2], 16) for i in (1, 3, 5)] for x in v["photos"]])
        v["colour"] = "#" + "".join(f"{int(round(x)):02x}" for x in np.median(cs, axis=0))
        if len(v["photos"]) < 3: print("FEWER THAN THREE PHOTOGRAPHS:", k)
    for k, v in foliage.items():
        cs = np.array([[int(x["colour"][i:i + 2], 16) for i in (1, 3, 5)] for x in v["photos"]])
        v["colour"] = "#" + "".join(f"{int(round(x)):02x}" for x in np.median(cs, axis=0))
        if len(v["photos"]) < FOL["min_photos"]: print("FOLIAGE FROM FEWER THAN", FOL["min_photos"], "PHOTOGRAPHS:", k)
    json.dump(foliage, open(os.path.join(out_dir, "measured_foliage.json"), "w"), indent=1)
    json.dump(measured, open(os.path.join(out_dir, "measured.json"), "w"), indent=1)
    json.dump(shown, open(os.path.join(out_dir, "measured_show.json"), "w"), indent=1)
    json.dump(flowers, open(os.path.join(out_dir, "measured_flower.json"), "w"), indent=1)
    print("wrote", os.path.join(out_dir, "measured.json"), "measured_show.json, measured_flower.json and measured_foliage.json")


if __name__ == "__main__":
    sys.exit(main())
