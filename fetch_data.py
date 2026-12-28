"""Downloads the three files this project needs from osf.io/kqjhr (Stachl et al., 2020, CC BY 4.0) into data/.

The archive there is a zip of about 570 MB. The server allows partial downloads, so only the zip's table of contents
and the three files are read (3 MB). Each file is compared with the checksum of the version used here.
"""
import hashlib
import json
import struct
import urllib.request
import zlib
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
LISTING = "https://api.osf.io/v2/nodes/kqjhr/files/osfstorage/?page%5Bsize%5D=100"
ARCHIVE = "Personality_Prediction_rev2.zip"
FILES = {
    "data/modeling/clusterdata.RDS": "79839e65e8ca0e7d57a36757361588f9caf49cfc3da6d1bf18a77792b780fa57",
    "data/modeling/selfreports/Items.csv": "e6ccf0178c00403e0110ac20932f498033dfdf70be87c8aff12e41b5efb3e6d6",
    "data/modeling/selfreports/OCEAN.csv": "6325a159074e7fa1c4f913233abf9cb5c38a71323faa87c720ed09585f5b298f",
}


def read(url, first=None, last=None):
    """Bytes first to last of the file, or the last bytes if only `last` is given."""
    span = f"bytes=-{last}" if first is None else f"bytes={first}-{last}"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": span}), timeout=120) as answer:
        assert answer.status == 206, "the server sent the whole file"
        return answer.read()


def contents(url):
    """name -> (compressed size, offset, method) for each file in the zip."""
    end = read(url, last=66000)
    at = end.rfind(b"PK\x05\x06")
    size, offset = struct.unpack("<II", end[at + 12:at + 20])
    table, files, p = read(url, offset, offset + size - 1), {}, 0
    while table[p:p + 4] == b"PK\x01\x02":
        method, = struct.unpack("<H", table[p + 10:p + 12])
        packed, = struct.unpack("<I", table[p + 20:p + 24])
        name, extra, comment = struct.unpack("<HHH", table[p + 28:p + 34])
        start, = struct.unpack("<I", table[p + 42:p + 46])
        files[table[p + 46:p + 46 + name].decode("utf-8", "replace")] = (packed, start, method)
        p += 46 + name + extra + comment
    return files


def main():
    DATA.mkdir(exist_ok=True)
    with urllib.request.urlopen(LISTING, timeout=60) as answer:
        entries = json.load(answer)["data"]
    url = next(e["links"]["download"] for e in entries if e["attributes"]["name"] == ARCHIVE)
    files = contents(url)
    for path, checksum in FILES.items():
        name = next(n for n in files if n.endswith(path) and "__MACOSX" not in n)
        packed, start, method = files[name]
        head = read(url, start, start + 29)
        skip = 30 + sum(struct.unpack("<HH", head[26:30]))
        body = read(url, start + skip, start + skip + packed - 1)
        body = zlib.decompress(body, -15) if method == 8 else body
        assert hashlib.sha256(body).hexdigest() == checksum, f"{path} has changed since this project was written"
        (DATA / Path(path).name).write_bytes(body)
        print(path, len(body))


if __name__ == "__main__":
    main()
