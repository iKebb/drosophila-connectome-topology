# Data

| File | Contents |
|---|---|
| `region_edges.csv` | Edge list of the undirected graph: 78 nodes and 885 edges |
| `region_matrix.csv` | Full 78 x 78 matrix before removing weak connections (rows send, columns receive) |
| `raw/` | Downloaded files, not stored in the repository |

Columns of `region_edges.csv`:

- `region_a`, `region_b`: the two brain regions, with the FlyWire short names.
- `synapses`: weight of the edge.
- `neurons`: the same connection when every neuron counts as one.

## How the graph is built

1. Keep the neurons that lie completely inside the brain (118,400 with inputs and outputs).
2. Share the synapses that each neuron makes among the regions where it receives signals.
3. Add up all the neurons and join both directions of each pair of regions.
4. Remove the connections of a region with itself.
5. Add edges from strongest to weakest and stop when all the regions are connected.

The edges kept hold 96.7% of the synapses between regions.

## Sources

- FlyWire Consortium, snapshot 783, [doi:10.5281/zenodo.10676866](https://doi.org/10.5281/zenodo.10676866), CC BY 4.0: synapses per neuron and region.
- [FlyWire Codex](https://codex.flywire.ai): neuron classification, under the Codex terms of use.
- [fafbseg-py](https://github.com/flyconnectome/fafbseg-py): region meshes, used only to draw the figure.
- Dorkenwald, S. et al. (2024) 'Neuronal wiring diagram of an adult brain', Nature, 634, pp. 124-138: projection method.
