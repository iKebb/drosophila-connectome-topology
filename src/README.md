# Source code

Run the scripts in this order from the root of the repository:

```
pip install -r requirements.txt
python src/download_data.py
python src/build_region_graph.py
python src/draw_region_graph.py
```

| Script | What it does | Output |
|---|---|---|
| `download_data.py` | Downloads the FlyWire files (about 250 MB) | `data/raw/` |
| `build_region_graph.py` | Builds the graph of the 78 brain regions | `data/region_edges.csv`, `data/region_matrix.csv` |
| `draw_region_graph.py` | Draws the graph over the brain | `results/region_graph.png` |
