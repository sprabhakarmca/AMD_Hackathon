import streamlit as st
import plotly.graph_objects as go


def render_graph_viz():
    fig = go.Figure()

    nodes = [
        {"id": "START", "x": 0, "y": 0, "color": "green"},
        {"id": "classify", "x": 1, "y": 0, "color": "blue"},
        {"id": "route", "x": 2, "y": 0, "color": "blue"},
        {"id": "realtime", "x": 3, "y": 1.5, "color": "orange"},
        {"id": "skip_realtime", "x": 3, "y": -1.5, "color": "gray"},
        {"id": "session_end", "x": 4, "y": 1.5, "color": "orange"},
        {"id": "skip_session_end", "x": 4, "y": -1.5, "color": "gray"},
        {"id": "return_visit", "x": 5, "y": 1.5, "color": "orange"},
        {"id": "skip_return_visit", "x": 5, "y": -1.5, "color": "gray"},
        {"id": "aggregate", "x": 6, "y": 0, "color": "blue"},
        {"id": "END", "x": 7, "y": 0, "color": "red"},
    ]

    edges = [
        ("START", "classify"),
        ("classify", "route"),
        ("route", "realtime"), ("route", "skip_realtime"),
        ("realtime", "session_end"), ("skip_realtime", "session_end"),
        ("realtime", "skip_session_end"), ("skip_realtime", "skip_session_end"),
        ("session_end", "return_visit"), ("skip_session_end", "return_visit"),
        ("session_end", "skip_return_visit"), ("skip_session_end", "skip_return_visit"),
        ("return_visit", "aggregate"), ("skip_return_visit", "aggregate"),
        ("aggregate", "END"),
    ]

    node_map = {n["id"]: n for n in nodes}

    for src, dst in edges:
        s = node_map[src]
        d = node_map[dst]
        fig.add_annotation(
            x=d["x"], y=d["y"],
            ax=s["x"], ay=s["y"],
            xref="x", yref="y",
            axref="x", ayref="y",
            showarrow=True,
            arrowhead=2,
            arrowsize=1.2,
            arrowwidth=1.5,
            arrowcolor="#888",
        )

    for n in nodes:
        fig.add_trace(go.Scatter(
            x=[n["x"]], y=[n["y"]],
            mode="markers+text",
            marker=dict(size=20, color=n["color"]),
            text=n["id"],
            textposition="middle center",
            textfont=dict(color="white", size=10),
            hoverinfo="text",
            hovertext=n["id"],
        ))

    fig.update_layout(
        title="LangGraph Orchestrator Flow",
        showlegend=False,
        xaxis=dict(visible=False, range=[-0.5, 7.5]),
        yaxis=dict(visible=False, range=[-2.5, 2.5]),
        height=400,
        margin=dict(l=10, r=10, t=40, b=10),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption("Green=Entry, Blue=Logic, Orange=Intervention, Red=Exit, Gray=Skip")
