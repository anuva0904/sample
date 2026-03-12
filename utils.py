import pandas as pd
import networkx as nx
import random


def parse_extended_time(time_str):
    if pd.isna(time_str):
        return pd.NaT

    parts = str(time_str).split(":")
    if len(parts) != 3:
        return pd.NaT

    h, m, s = map(int, parts)

    extra_days = h // 24
    h = h % 24

    base = pd.Timestamp(1970,1,1,h,m,s)

    return base + pd.Timedelta(days=extra_days)


def load_data(path):

    df = pd.read_csv(path)

    df['arrival_time'] = df['arrival_time'].astype(str).apply(parse_extended_time)
    df['departure_time'] = df['departure_time'].astype(str).apply(parse_extended_time)

    df = df.sort_values(['route_id','trip_id','departure_time'])

    df['next_stop_id'] = df.groupby(['route_id','trip_id'])['stop_id'].shift(-1)
    df['next_arrival'] = df.groupby(['route_id','trip_id'])['arrival_time'].shift(-1)

    df['travel_time'] = (df['next_arrival'] - df['departure_time']).dt.total_seconds()

    edge_df = df[df['travel_time'].notna()]
    edge_df = edge_df[(edge_df['travel_time']>0) & (edge_df['travel_time']<7200)]

    return df, edge_df


def build_graph(edge_df):

    G = nx.DiGraph()

    stops = edge_df[['stop_id','stop_name','stop_lat','stop_lon']].drop_duplicates()

    # Add nodes
    for _,r in stops.iterrows():
        G.add_node(
            r['stop_id'],
            name=r['stop_name'],
            lat=r['stop_lat'],
            lon=r['stop_lon']
        )

    # Add edges
    agg = edge_df.groupby(['stop_id','next_stop_id'])['travel_time'].mean().reset_index()

    for _,r in agg.iterrows():

        G.add_edge(
            r['stop_id'],
            r['next_stop_id'],
            time_mean=float(r['travel_time'])
        )

    # ⭐ ADD SYNTHETIC CONNECTIONS (creates alternative routes)
    nodes = list(G.nodes)

    for _ in range(200):

        a = random.choice(nodes)
        b = random.choice(nodes)

        if a != b and not G.has_edge(a,b):

            G.add_edge(
                a,
                b,
                time_mean=random.randint(200,800)
            )

    return G
