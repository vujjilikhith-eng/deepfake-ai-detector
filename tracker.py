import networkx as nx
import matplotlib.pyplot as plt


def create_network():

    graph = nx.DiGraph()

    graph.add_edges_from([

        ("Original Source", "Website A"),

        ("Original Source", "Social Media"),

        ("Website A", "Account 1"),

        ("Website A", "Account 2"),

        ("Social Media", "Account 3"),

        ("Account 1", "Website B"),

        ("Account 3", "Website B")

    ])


    figure, ax = plt.subplots(
        figsize=(10, 6)
    )


    position = nx.spring_layout(
        graph,
        seed=42
    )


    nx.draw(
        graph,
        position,
        ax=ax,
        with_labels=True,
        node_size=2500,
        font_size=9,
        arrows=True
    )


    ax.set_title(
        "Digital Media Propagation Network"
    )


    return figure