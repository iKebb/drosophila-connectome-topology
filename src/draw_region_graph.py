"""Draw the region graph over a front view of the fly brain."""

import zipfile
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection

ROOT= Path(__file__).resolve().parent.parent

INK=    "#2B2F36"
BRAIN=  "#E6EAEE"
MAIN=   "#33475B"
AMBER=  "#8A7350"
VISUAL= {"ME", "LO", "LOP", "LA", "AME"}


def read_mesh(archive, region):
  """Return the vertices and triangles of one region (binary PLY file)."""
  content=      archive.read(f"{region}.ply")
  header, body= content.split(b"end_header\n", 1)
  if b"binary_little_endian" not in header:
    raise ValueError(f"{region}: unexpected mesh format")
  sizes=    [int(line.split()[-1]) for line in header.splitlines() if line.startswith(b"element")]
  layout=   np.dtype([("size", "<i4"), ("corners", "<i4", 3)])
  vertices= np.frombuffer(body, "<f4", sizes[0] * 3).reshape(-1, 3)
  faces=    np.frombuffer(body, layout, sizes[1], offset=vertices.nbytes)
  return vertices, faces["corners"]


def centre_of(triangles):
  """Return the centre of a set of 2D triangles, weighted by their area."""
  side_a= triangles[:, 1] - triangles[:, 0]
  side_b= triangles[:, 2] - triangles[:, 0]
  areas=  np.abs(side_a[:, 0] * side_b[:, 1] - side_a[:, 1] * side_b[:, 0])
  return np.average(triangles.mean(axis=1), axis=0, weights=areas)


def main():
  edges=   pd.read_csv(ROOT / "data" / "region_edges.csv")
  regions= sorted(set(edges.region_a) | set(edges.region_b))
  figure=  plt.figure(figsize=(9.2, 5.0))
  axes=    figure.add_axes([0, 0, 1, 1])
  centres= {}

  with zipfile.ZipFile(ROOT / "data" / "raw" / "JFRC2NP.surf.fw.zip") as archive:
    for region in regions:
      vertices, corners= read_mesh(archive, region)
      flat=            vertices[:, :2] / 1000
      centres[region]= centre_of(flat[corners])
      axes.add_collection(PolyCollection(flat[corners], facecolor=BRAIN, edgecolor=BRAIN, linewidth=0.4, zorder=1))

  # Weak edges go first so the strong ones stay on top.
  edges=    edges.sort_values("synapses")
  strength= np.sqrt(edges.synapses / edges.synapses.max()).to_numpy()
  lines=    [(centres[a], centres[b]) for a, b in zip(edges.region_a, edges.region_b)]
  colors=   [matplotlib.colors.to_rgba(MAIN, 0.10 + 0.75 * s) for s in strength]
  axes.add_collection(LineCollection(lines, linewidths=0.3 + 9 * strength, colors=colors, capstyle="round", zorder=2))

  totals= pd.concat([edges.set_index("region_a").synapses, edges.set_index("region_b").synapses]).groupby(level=0).sum()
  sizes=  40 + 560 * np.sqrt(totals[regions] / totals.max())
  points= np.array([centres[region] for region in regions])
  fills=  [AMBER if region.split("_")[0] in VISUAL else MAIN for region in regions]
  axes.scatter(points[:, 0], points[:, 1], s=sizes, c=fills, edgecolors="white", linewidths=1.5, zorder=3)

  axes.set_aspect("equal")
  axes.margins(0.01)
  axes.autoscale_view()
  axes.invert_yaxis()
  # The scanned volume is mirrored, so flip it to see the fly from the front.
  axes.invert_xaxis()
  axes.axis("off")
  figure.text(0.03, 0.93, "Visual regions", color=AMBER, size=20, weight="bold", family="Arial", va="center")
  figure.text(0.97, 0.93, "Central brain", color=MAIN, size=20, weight="bold", family="Arial", va="center", ha="right")
  figure.text(0.5, 0.05, "Front view. Thicker line = more synapses.", color=INK, size=18, family="Arial", va="center", ha="center")
  target= ROOT / "results" / "region_graph.png"
  figure.savefig(target, dpi=300, facecolor="white")
  print(f"saved {target.name}: {len(regions)} nodes, {len(edges)} edges")

if __name__ == "__main__":
  main()
