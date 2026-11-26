import networkx as nx
import matplotlib.pyplot as plt
from graph_utils.convert_to_igraph import convert_to_igraph
from rs_metrics.availability import calculate_availability

G = nx.path_graph(4)

g = convert_to_igraph(G)

A = {
    0: 0.99,
    1: 0.99,
    2: 0.99,
    3: 0.99,
}

resultado = calculate_availability(
    g,
    "rs_value",
    A_dic=A,
    num_nodes=6,   #Should be source-destination pairs
)

print(resultado)



