"""Gather what the public page needs in out/site/, ready for Cloudflare.

The page itself is small and always fresh. Everything else lies in a folder named after its contents, so browsers may
keep it for a year, and a new map never mixes with files of an old one."""

import base64
import hashlib
import shutil
import sys
from pathlib import Path

OUT, SITE, SOURCE = Path("out"), Path("out/site"), Path(__file__).parent
# What the paid plan of Cloudflare Workers takes.
MOST_FILES, MOST_BYTES = 100_000, 25 * 2 ** 20
PARTS = {"tiles": "*.js", "horizon": "*.js", "textures": "*.js", "minimap": "*.webp"}
page_only = sys.argv[1:] == ["--page-only"]
if page_only:
    PARTS = {}

files = [path for part, kind in PARTS.items() for path in (OUT / part).rglob(kind)]
contribute = OUT / "contribute/index.html"
if contribute.is_file() and not page_only:
    # Its script goes with the page, not with the map.
    files.extend(path for path in contribute.parent.glob("*.js") if path.name != "app.js")
files.sort()
for part in PARTS:
    if not any(path.is_relative_to(OUT / part) for path in files):
        raise SystemExit(f"out/{part}/ is empty. Run ./scripts/viewer.sh first.")
large = [path for path in files if path.stat().st_size > MOST_BYTES]
if large:
    raise SystemExit("Larger than 25 MiB: " + ", ".join(map(str, large)))
# Leave room for the pages, the preview, the headers and play.js.
count = len(files) + 4 + 2 * contribute.is_file()
if count > MOST_FILES:
    raise SystemExit(f"{count:,} files, and Cloudflare takes {MOST_FILES:,}.")

digest = hashlib.blake2b(digest_size=5)
for path in files:
    digest.update(str(path.relative_to(OUT)).encode())
    digest.update(path.read_bytes())
version = (SOURCE / "map-version.txt").read_text().strip() if page_only else "v-" + digest.hexdigest()

shutil.rmtree(SITE, ignore_errors=True)
SITE.mkdir(parents=True)
for path in files:
    copy = SITE / version / path.relative_to(OUT)
    copy.parent.mkdir(parents=True, exist_ok=True)
    # A link takes no room on the disk.
    copy.hardlink_to(path)

page = (OUT / "map.html").read_text()
head = '<meta charset="utf-8">\n'
assert page.count(head) == 1
page = page.replace(head, f'{head}<base href="/{version}/">\n')
(SITE / "index.html").write_text(page)
if contribute.is_file():
    target = SITE / "contribute/index.html"
    target.parent.mkdir()
    content = contribute.read_text().replace(head, f'{head}<base href="/{version}/contribute/">\n')
    target.write_text(content.replace('href="../map.html"', 'href="/"').replace('src="app.js"', 'src="/contribute/app.js"'))
    shutil.copy(contribute.with_name("app.js"), target.parent)
shutil.copy(SOURCE / "src/preview.jpg", SITE / "preview.jpg")
shutil.copy(OUT / "play.js", SITE / "play.js")

# Only the scripts that are in the page now may run, besides those in its own files.
scripts = [part.split("</script>")[0] for part in page.split("<script>")[1:]]
hashes = " ".join(f"'sha256-{base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()}'" for script in scripts)
(SITE / "_headers").write_text(f"""/*
  Content-Security-Policy: default-src 'none'; script-src 'self' {hashes}; worker-src blob:; connect-src 'self' data:; img-src 'self' data:; style-src 'unsafe-inline'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'
  Cross-Origin-Opener-Policy: same-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Referrer-Policy: strict-origin-when-cross-origin
  X-Content-Type-Options: nosniff
/{version}/*
  Cache-Control: public, max-age=31536000, immutable
""")
print(f"out/site/ has {count:,} files and {sum(path.stat().st_size for path in files) / 1e9:.2f} GB, in {version}.")
