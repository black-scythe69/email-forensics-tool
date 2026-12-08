import pathlib
import tarfile
import urllib.request

BASE = "https://spamassassin.apache.org/old/publiccorpus"
OUT = pathlib.Path("data/raw/spamassassin")
OUT.mkdir(parents=True, exist_ok=True)

for name in ("20030228_easy_ham", "20030228_easy_ham_2", "20030228_hard_ham"):
    archive = OUT / f"{name}.tar.bz2"
    if not archive.exists() or archive.stat().st_size < 100_000:
        print("downloading", name)
        with urllib.request.urlopen(f"{BASE}/{name}.tar.bz2", timeout=60) as r:
            archive.write_bytes(r.read())
    dest = OUT / name
    dest.mkdir(exist_ok=True)
    with tarfile.open(archive, "r:bz2") as t:
        t.extractall(dest, filter="data")
    count = sum(1 for f in dest.rglob("*") if f.is_file())
    print("extracted", name, "->", count, "files")