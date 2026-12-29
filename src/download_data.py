"""Download the public FlyWire files (snapshot 783) used to build the region graph."""

import hashlib
import shutil
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW=    Path(__file__).resolve().parent.parent / "data" / "raw"
ZENODO= "https://zenodo.org/records/10676866/files"
CODEX=  "https://storage.googleapis.com/flywire-data/codex/data/fafb/783"
MESHES= "https://raw.githubusercontent.com/flyconnectome/fafbseg-py/HEAD/fafbseg/data"

# File name, address and published MD5 checksum (None when the source gives none).
FILES= [
  (
    "per_neuron_neuropil_count_pre_783.feather",
    f"{ZENODO}/per_neuron_neuropil_count_pre_783.feather?download=1",
    "90fcdb42c1ba05ed92820840fa1e6ba0",
  ),
  (
    "per_neuron_neuropil_count_post_783.feather",
    f"{ZENODO}/per_neuron_neuropil_count_post_783.feather?download=1",
    "bb5999f10920ade803d9f37097a43a56",
  ),
  ("classification.csv.gz", f"{CODEX}/classification.csv.gz", None),
  ("JFRC2NP.surf.fw.zip", f"{MESHES}/JFRC2NP.surf.fw.zip", None),
]


def md5(path):
  digest= hashlib.md5()
  with open(path, "rb") as stream:
    for block in iter(lambda: stream.read(1 << 20), b""):
      digest.update(block)
  return digest.hexdigest()


def fetch(item):
  name, url, checksum= item
  target=  RAW / name
  partial= RAW / (name + ".part")
  if not target.exists():
    with urllib.request.urlopen(url) as response, open(partial, "wb") as stream:
      shutil.copyfileobj(response, stream)
    partial.replace(target)
  if checksum and md5(target) != checksum:
    raise ValueError(f"{name}: checksum does not match, delete the file and try again")
  return f"{name}: {target.stat().st_size / 1e6:.1f} MB ready"


if __name__ == "__main__":
  RAW.mkdir(parents=True, exist_ok=True)
  with ThreadPoolExecutor() as pool:
    for message in pool.map(fetch, FILES):
      print(message)
