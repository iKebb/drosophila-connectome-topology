"""Build the undirected, weighted graph of the 78 fly brain regions.

Each node is a brain region (neuropil). The weight of an edge is the number of
synapses that carry signals between its two regions.

A fly neuron usually receives synapses in some regions and makes synapses in
others. The synapses a neuron makes in region B are shared among the regions
where it listens, in proportion to the synapses it receives in each one. This is
the projectome of Dorkenwald et al. (2024), but weighted by synapses. The
original version, where every neuron counts as one, is kept in a second column.
"""

from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

DATA= Path(__file__).resolve().parent.parent / "data"
RAW=  DATA / "raw"


def load_counts(name, neurons):
  """Return the table neuron x region with the number of synapses."""
  counts= pd.read_feather(RAW / name)
  counts= counts.set_axis(["neuron", "region", "synapses"], axis=1)
  # "None" marks synapses that fall outside every region.
  counts= counts[counts.neuron.isin(neurons) & (counts.region != "None")]
  return counts.pivot_table(
    index="neuron", columns="region", values="synapses", aggfunc="sum", fill_value=0
  )


def projection_matrices(inputs, outputs):
  """Return two region x region matrices: weight in synapses and in neurons."""
  regions= sorted(set(inputs.columns) | set(outputs.columns))
  # A neuron needs both inputs and outputs to connect two regions.
  neurons=   inputs.index.intersection(outputs.index)
  received=  inputs.reindex(index=neurons, columns=regions, fill_value=0).to_numpy(float)
  made=      outputs.reindex(index=neurons, columns=regions, fill_value=0).to_numpy(float)
  share_in=  received / received.sum(axis=1, keepdims=True)
  share_out= made / made.sum(axis=1, keepdims=True)
  synapses=  pd.DataFrame(share_in.T @ made, regions, regions)
  units=     pd.DataFrame(share_in.T @ share_out, regions, regions)
  return synapses, units, len(neurons)


def undirected_edges(synapses, units):
  """Add both directions of every pair, drop self-loops and sort by weight."""
  regions=     synapses.index.to_numpy()
  first, last= np.triu_indices(len(regions), k=1)
  edges= pd.DataFrame({
    "region_a": regions[first],
    "region_b": regions[last],
    "synapses": (synapses + synapses.T).to_numpy()[first, last],
    "neurons":  (units + units.T).to_numpy()[first, last],
  })
  edges= edges[edges.synapses > 0]
  return edges.sort_values("synapses", ascending=False, ignore_index=True)


def strongest_connected(edges, regions):
  """Keep the strongest edges, stopping when every region can be reached."""
  graph= nx.Graph()
  graph.add_nodes_from(regions)
  for count, edge in enumerate(edges.itertuples(), start=1):
    graph.add_edge(edge.region_a, edge.region_b, weight=edge.synapses)
    if nx.is_connected(graph):
      return graph, edges.head(count)
  raise ValueError("the regions cannot be connected with the available edges")


def main():
  classes=   pd.read_csv(RAW / "classification.csv.gz")
  intrinsic= classes.root_id[classes.flow == "intrinsic"]
  inputs=    load_counts("per_neuron_neuropil_count_post_783.feather", intrinsic)
  outputs=   load_counts("per_neuron_neuropil_count_pre_783.feather", intrinsic)

  synapses, units, used= projection_matrices(inputs, outputs)
  every_edge=            undirected_edges(synapses, units)
  graph, edges=          strongest_connected(every_edge, synapses.index)

  synapses.round(1).to_csv(DATA / "region_matrix.csv", index_label="from_region")
  edges.round({"synapses": 0, "neurons": 2}).astype({"synapses": int}).to_csv(
    DATA / "region_edges.csv", index=False
  )

  print(f"neurons in the snapshot:         {len(classes):,}")
  print(f"neurons used:                    {used:,}")
  print(f"nodes (brain regions):           {graph.number_of_nodes()}")
  print(f"region pairs with any synapse:   {len(every_edge):,}")
  print(f"edges kept:                      {graph.number_of_edges():,}")
  print(f"weakest edge kept (synapses):    {edges.synapses.min():,.0f}")
  print(f"share of inter-region synapses:  {edges.synapses.sum() / every_edge.synapses.sum():.1%}")
  print(f"density:                         {nx.density(graph):.1%}")
  print(f"connected:                       {nx.is_connected(graph)}")
  print(f"average shortest path (hops):    {nx.average_shortest_path_length(graph):.2f}")
  print(f"diameter (hops):                 {nx.diameter(graph)}")
  print(f"average clustering:              {nx.average_clustering(graph):.2f}")
  print("strongest edges:")
  print(edges.head(5).round(0).to_string(index=False))


if __name__ == "__main__":
  main()
