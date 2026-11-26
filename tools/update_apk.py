#!/usr/bin/env python3
"""Updates the website after a new Android build.

Usage: update_apk.py <path-to-apk> <version>      (run from the root of the tebesa-site repo)
- copies the APK to download/tebesa-dating.apk
- rewrites the version, size and SHA-256 checksum shown on index.html and am/index.html
- refreshes the sitemap date
"""
import hashlib, re, shutil, sys, datetime, pathlib

apk, version = sys.argv[1], sys.argv[2]
if not re.fullmatch(r"\d+\.\d+\.\d+", version):
    sys.exit("bad version: " + version)
root = pathlib.Path(".")
data = pathlib.Path(apk).read_bytes()
if data[:2] != b"PK" or len(data) < 500_000:
    sys.exit("this does not look like an APK")
sha = hashlib.sha256(data).hexdigest()
size = f"{len(data) / 1048576:.1f}"

dest = root / "download" / "tebesa-dating.apk"
dest.parent.mkdir(exist_ok=True)
shutil.copyfile(apk, dest)

for page in ("index.html", "am/index.html"):
    p = root / page
    s = p.read_text(encoding="utf-8")
    n = s
    n = re.sub(r'(<code class="sha">)[0-9a-f]{64}(</code>)', rf"\g<1>{sha}\g<2>", n)
    n = re.sub(r"((?:Version |ስሪት )) ?\d+\.\d+\.\d+", rf"\g<1>{version}", n)
    n = re.sub(r'("softwareVersion": ?")[^"]+(")', rf"\g<1>{version}\g<2>", n)
    n = re.sub(r'("fileSize": ?")[\d.]+MB(")', rf"\g<1>{size}MB\g<2>", n)
    n = re.sub(r"[\d.]+ (MB|ሜባ)", lambda m: f"{size} {m.group(1)}", n)
    if n == s:
        print(page, "unchanged")
    p.write_text(n, encoding="utf-8")

sm = root / "sitemap.xml"
if sm.exists():
    today = datetime.date.today().isoformat()
    sm.write_text(re.sub(r"<lastmod>[^<]+</lastmod>", f"<lastmod>{today}</lastmod>", sm.read_text(encoding="utf-8")), encoding="utf-8")

print(f"site updated: version {version}, {size} MB, sha256 {sha[:12]}...")
