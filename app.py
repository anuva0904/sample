import streamlit as st
import pandas as pd
import pydeck as pdk
import matplotlib.pyplot as plt

from utils import load_data, build_graph
from route_optimizer.optimizer import find_shortest_route


# ===============================
# PAGE CONFIG
# ===============================

st.set_page_config(
    page_title="AI Bus Route Optimization",
    page_icon="🚌",
    layout="wide"
)

st.title("🚌 AI Bus Route Optimization System")
st.write("Find the fastest route between two bus stops using AI")

# ===============================
# LOAD DATA
# ===============================

DATA_PATH = "data/final_merged_with_stops.csv"

df, edge_df = load_data(DATA_PATH)
G = build_graph(edge_df)

st.success("Dataset Loaded Successfully")

# ===============================
# STOP LIST
# ===============================

stops = df[['stop_id','stop_name','stop_lat','stop_lon']].drop_duplicates()

stop_lookup = dict(zip(stops.stop_name, stops.stop_id))

# ===============================
# SIDEBAR CONTROLS
# ===============================

st.sidebar.header("Route Selection")

start_stop = st.sidebar.selectbox(
    "Select Start Stop",
    stops.stop_name
)

end_stop = st.sidebar.selectbox(
    "Select Destination Stop",
    stops.stop_name
)

# ===============================
# FIND ROUTE
# ===============================

if st.sidebar.button("Find Optimal Route"):

    start_id = stop_lookup[start_stop]
    end_id = stop_lookup[end_stop]

    route, total_time = find_shortest_route(G, start_id, end_id)

    if route is None:

        st.error("No route found between selected stops")

    else:

        st.success("Optimal Route Found")

        # =================================
        # ROUTE DATAFRAME
        # =================================

        route_df = stops[stops['stop_id'].isin(route)].copy()

        route_df = route_df.set_index("stop_id").loc[route].reset_index()

        # =================================
        # ROUTE SUMMARY PANEL
        # =================================

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Stops", len(route))
        col2.metric("Estimated Time", f"{int(total_time/60)} minutes")
        col3.metric("Graph Nodes", G.number_of_nodes())

        st.divider()

        # =================================
        # ROUTE LIST
        # =================================

        st.subheader("Route Stops")

        for stop in route_df.stop_name:
            st.write("➡️", stop)

        st.divider()

        # =================================
        # MAP VISUALIZATION
        # =================================

        st.subheader("Route Map")

        coords = route_df.apply(
            lambda r: [r['stop_lon'], r['stop_lat']], axis=1
        ).tolist()

        path_layer = pdk.Layer(
            "PathLayer",
            data=[{"path": coords}],
            get_path="path",
            get_color=[255,0,0],
            get_width=5
        )

        points_layer = pdk.Layer(
            "ScatterplotLayer",
            data=route_df,
            get_position='[stop_lon, stop_lat]',
            get_fill_color=[0,200,255],
            get_radius=120
        )

        view_state = pdk.ViewState(
            latitude=route_df.stop_lat.mean(),
            longitude=route_df.stop_lon.mean(),
            zoom=12
        )

        deck = pdk.Deck(
            layers=[path_layer, points_layer],
            initial_view_state=view_state
        )

        st.pydeck_chart(deck)

        st.divider()

        # =================================
        # TRAVEL TIME CHART
        # =================================

        st.subheader("Travel Time Distribution")

        fig, ax = plt.subplots()

        ax.hist(edge_df["travel_time"], bins=40)

        ax.set_xlabel("Travel Time (seconds)")
        ax.set_ylabel("Frequency")
        ax.set_title("Distribution of Stop-to-Stop Travel Times")

        st.pyplot(fig)

# ===============================
# GRAPH INFO
# ===============================

st.sidebar.divider()

st.sidebar.write("Graph Statistics")

st.sidebar.write("Nodes:", G.number_of_nodes())
st.sidebar.write("Edges:", G.number_of_edges())