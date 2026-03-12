import networkx as nx


def find_shortest_route(G,start,end):

    try:

        route = nx.shortest_path(
            G,
            source=start,
            target=end,
            weight="time_mean"
        )

        time = nx.shortest_path_length(
            G,
            source=start,
            target=end,
            weight="time_mean"
        )

        return route,time

    except:

        return None,None