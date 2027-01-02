#!/usr/bin/env python3
"""Refresh the home page's Instagram row from @azzistudios.

Run by .github/workflows/instagram.yml. Reads the newest posts through the
Instagram API, saves each cover into
brand_assets/instagram/feed/ and writes brand_assets/instagram/feed.json, which
index.html reads to fill the tiles after the pinned ones.

The key is read from the IG_ACCESS_TOKEN environment variable and is never
printed or written anywhere. Without it the script does nothing, and the page
keeps the tiles written in index.html.

  python3 scripts/instagram_feed.py            refresh the feed
  python3 scripts/instagram_feed.py --renew    renew the key (prints nothing secret)

Two kinds of key work. One from Instagram Login (starts with "IG") is read on
graph.instagram.com and lasts 60 days, so --renew extends it. One from Meta's
Unified or Facebook login (a system-user key limited to instagram_basic) is
read on graph.facebook.com through the account id and does not expire.

IG_API_BASE may point at a folder of fixtures for a local test.
"""
import io
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "brand_assets", "instagram", "feed")
OUT_JSON = os.path.join(ROOT, "brand_assets", "instagram", "feed.json")
API = os.environ.get("IG_API_BASE", "https://graph.instagram.com")
FB_API = "https://graph.facebook.com"
IG_USER_ID = os.environ.get("IG_USER_ID", "17841472492933066")  # @azzistudios
VERSION = "v27.0"
WANT = 9          # tiles after the pinned ones
MINIMUM = 6       # fewer than this and the page keeps what it has
WIDTH = 720
HIDDEN = {"DhnBpkLuZqD"}  # posts Marc keeps off the website; they stay on Instagram
FIELDS = ("id,media_type,media_url,thumbnail_url,permalink,timestamp,caption,"
          "children{media_type,media_url,thumbnail_url}")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "site-feed"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read()


def why(e, secret):
    """Meta's own error code and message, with the key scrubbed. Never the URL."""
    if isinstance(e, urllib.error.HTTPError):
        try:
            err = json.loads(e.read()).get("error", {})
            msg = str(err.get("message", ""))[:200]
            if secret:
                msg = msg.replace(secret, "[key]")
            return f"HTTP {e.code}, code {err.get('code')}: {msg}"
        except Exception:
            return f"HTTP {e.code}"
    return type(e).__name__


def api(path, base=None, **params):
    base = base or API
    if base.startswith("http"):
        url = f"{base}/{path}?{urllib.parse.urlencode(params)}"
    else:  # local fixtures
        url = "file://" + os.path.join(base, path.replace("/", "_") + ".json")
    return json.loads(get(url))


def read_posts(token):
    """Newest posts, from whichever host accepts this kind of key."""
    if not API.startswith("http") or token.startswith("IG"):
        routes = [(API, f"{VERSION}/me/media")]
    else:
        routes = [(FB_API, f"{VERSION}/{IG_USER_ID}/media"), (API, f"{VERSION}/me/media")]
    errors = []
    for base, path in routes:
        try:
            return api(path, base=base, fields=FIELDS, limit=30, access_token=token)
        except Exception as e:
            host = urllib.parse.urlparse(base).netloc or "fixtures"
            errors.append(f"{host}: {why(e, token)}")
    sys.exit("Instagram request failed. " + " | ".join(errors))


def shortcode(link):
    m = re.search(r"/(?:p|reel|tv)/([^/?#]+)", link or "")
    return m.group(1) if m else None


def pinned_codes():
    """Posts already written in index.html as pinned tiles."""
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    return set(re.findall(r'data-ig="pin"[^>]*?/(?:p|reel)/([^/"]+)/', html))


def cover_url(m):
    if m.get("media_type") == "VIDEO":
        return m.get("thumbnail_url")
    if m.get("media_url") and m.get("media_type") != "CAROUSEL_ALBUM":
        return m["media_url"]
    for c in (m.get("children") or {}).get("data", []):
        u = c.get("thumbnail_url") if c.get("media_type") == "VIDEO" else c.get("media_url")
        if u:
            return u
    return m.get("media_url") or m.get("thumbnail_url")


def alt_text(m):
    line = (m.get("caption") or "").strip().split("\n")[0]
    line = re.sub(r"\s+", " ", re.sub(r"[#@]\S+", "", line)).strip(" .,-")
    if len(line) > 90:
        line = line[:90].rsplit(" ", 1)[0]
    return f"{line}, a post by Azzi Studios" if line else "A post by Azzi Studios on Instagram"


def save_cover(url, dest):
    """Whole picture, upright, sRGB kept, never cropped; width 720."""
    from PIL import Image, ImageOps
    im = Image.open(io.BytesIO(get(url)))
    icc = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im).convert("RGB")
    if im.width > WIDTH:
        im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
    kw = {"icc_profile": icc} if icc else {}
    im.save(dest, "JPEG", quality=84, optimize=True, **kw)
    return im.size


def refresh(token):
    data = read_posts(token)
    posts = data.get("data")
    if not isinstance(posts, list):
        sys.exit("Instagram answered without a list of posts; nothing changed.")
    skip = pinned_codes() | HIDDEN
    os.makedirs(OUT_DIR, exist_ok=True)
    old = {}
    if os.path.exists(OUT_JSON):
        try:
            old = {i["id"]: i for i in json.load(open(OUT_JSON))["items"]}
        except Exception:
            old = {}
    items = []
    for m in posts:
        code = shortcode(m.get("permalink"))
        mid = str(m.get("id", ""))
        if not code or code in skip or not re.fullmatch(r"\d+", mid):
            continue
        name = f"{mid}.jpg"
        dest = os.path.join(OUT_DIR, name)
        if mid in old and os.path.exists(dest):
            w, h = old[mid]["w"], old[mid]["h"]
        else:
            url = cover_url(m)
            if not url:
                continue
            try:
                w, h = save_cover(url, dest)
            except Exception as e:
                print(f"skipped {code}: {type(e).__name__}")
                continue
        kind = "reel" if "/reel/" in m["permalink"] else "p"
        items.append({"id": mid, "href": f"https://www.instagram.com/{kind}/{code}/",
                      "src": f"brand_assets/instagram/feed/{name}", "w": w, "h": h,
                      "alt": alt_text(m)})
        if len(items) == WANT:
            break
    if len(items) < MINIMUM:
        sys.exit(f"Only {len(items)} usable posts; the page keeps what it has.")
    keep = {i["id"] + ".jpg" for i in items}
    for f in os.listdir(OUT_DIR):
        if f.endswith(".jpg") and f not in keep:
            os.remove(os.path.join(OUT_DIR, f))
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump({"items": items}, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print(f"{len(items)} posts in the feed; newest {items[0]['href']}")


def renew(token):
    """Extend the key by 60 days. Writes the result to $IG_RENEWED (a file the
    workflow reads) only when Instagram hands back a different key."""
    if API.startswith("http") and not token.startswith("IG"):
        print("This key is not a 60-day Instagram Login key: nothing to renew.")
        return
    try:
        data = api("refresh_access_token", grant_type="ig_refresh_token", access_token=token)
    except Exception as e:
        sys.exit(f"Renewal failed. {why(e, token)}")
    new = data.get("access_token")
    if not new:
        sys.exit("Renewal answered without a key; the old one stays in use.")
    days = int(data.get("expires_in", 0)) // 86400
    if new == token:
        print(f"Key renewed in place, valid {days} more days.")
        return
    out = os.environ.get("IG_RENEWED")
    if out:
        with open(out, "w") as fh:
            fh.write(new)
    print(f"Instagram issued a new key, valid {days} days; it has to be stored.")


if __name__ == "__main__":
    tok = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if not tok:
        print("No IG_ACCESS_TOKEN set: nothing to do, the page keeps its own tiles.")
        sys.exit(0)
    (renew if "--renew" in sys.argv else refresh)(tok)
