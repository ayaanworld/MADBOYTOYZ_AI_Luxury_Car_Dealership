"""
MADBOYTOYZ - Visualizations
Plotly chart factories with premium dark theme.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

# ── Theme ─────────────────────────────────────────────────────────────────────

THEME = dict(
    paper_bgcolor="#111111",
    plot_bgcolor="#111111",
    font=dict(color="#f0f0f0", family="Inter, sans-serif"),
    colorway=["#cc0000", "#ff4444", "#990000", "#ff8888",
              "#660000", "#ffbbbb", "#441111", "#ff2222"],
    xaxis=dict(gridcolor="#222222", linecolor="#333333"),
    yaxis=dict(gridcolor="#222222", linecolor="#333333"),
)

ACCENT = "#cc0000"
SECONDARY = "#444444"


def apply_theme(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        paper_bgcolor=THEME["paper_bgcolor"],
        plot_bgcolor=THEME["plot_bgcolor"],
        font=THEME["font"],
        margin=dict(t=40, b=40, l=40, r=20),
    )
    fig.update_xaxes(gridcolor="#1e1e1e", linecolor="#333333", tickfont=dict(color="#aaaaaa"))
    fig.update_yaxes(gridcolor="#1e1e1e", linecolor="#333333", tickfont=dict(color="#aaaaaa"))
    return fig


# ── Chart factories ───────────────────────────────────────────────────────────

def bar_chart(x, y, title="", xlabel="", ylabel="", color=ACCENT,
              orientation="v", text_auto=False):
    if orientation == "h":
        fig = go.Figure(go.Bar(x=y, y=x, orientation="h",
                               marker_color=color,
                               text=[f"{v:,.0f}" for v in y] if text_auto else None,
                               textposition="outside",
                               textfont=dict(color="#ffffff", size=11)))
        fig.update_layout(title=title, xaxis_title=ylabel, yaxis_title=xlabel,
                          **{k: v for k, v in THEME.items() if k not in ("xaxis", "yaxis")})
    else:
        fig = go.Figure(go.Bar(x=x, y=y, marker_color=color,
                               text=[f"{v:,.0f}" for v in y] if text_auto else None,
                               textposition="outside",
                               textfont=dict(color="#ffffff", size=11)))
        fig.update_layout(title=title, xaxis_title=xlabel, yaxis_title=ylabel,
                          **{k: v for k, v in THEME.items() if k not in ("xaxis", "yaxis")})
    return apply_theme(fig)


def pie_chart(labels, values, title="", hole=0.4):
    colors = ["#cc0000", "#ff4444", "#990000", "#ff8888",
              "#660000", "#ffbbbb", "#441111", "#ff2222",
              "#bb0000", "#dd3333"]
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=hole,
        marker=dict(colors=colors[:len(labels)],
                    line=dict(color="#111111", width=2)),
        textfont=dict(color="#ffffff"),
        hovertemplate="%{label}: %{value:,}<br>%{percent}<extra></extra>"
    ))
    fig.update_layout(title=title,
                      paper_bgcolor=THEME["paper_bgcolor"],
                      font=THEME["font"],
                      legend=dict(font=dict(color="#aaaaaa")),
                      margin=dict(t=40, b=20, l=20, r=20))
    return fig


def line_chart(x, y, title="", xlabel="", ylabel="", name=""):
    fig = go.Figure(go.Scatter(
        x=x, y=y, mode="lines+markers", name=name,
        line=dict(color=ACCENT, width=2),
        marker=dict(color=ACCENT, size=6),
        fill="tozeroy",
        fillcolor="rgba(204,0,0,0.08)"
    ))
    fig.update_layout(title=title, xaxis_title=xlabel, yaxis_title=ylabel,
                      **{k: v for k, v in THEME.items() if k not in ("xaxis", "yaxis")})
    return apply_theme(fig)


def histogram_chart(data, title="", xlabel="", nbins=40, color=ACCENT):
    fig = go.Figure(go.Histogram(
        x=data, nbinsx=nbins,
        marker_color=color,
        marker_line=dict(color="#111111", width=0.5),
        opacity=0.85
    ))
    fig.update_layout(title=title, xaxis_title=xlabel, yaxis_title="Count",
                      **{k: v for k, v in THEME.items() if k not in ("xaxis", "yaxis")})
    return apply_theme(fig)


def scatter_chart(x, y, title="", xlabel="", ylabel="", color_col=None,
                  hover_name=None, df=None):
    if df is not None and color_col and color_col in df.columns:
        fig = px.scatter(df, x=x, y=y, color=color_col,
                         title=title, labels={x: xlabel, y: ylabel},
                         hover_name=hover_name,
                         color_discrete_sequence=["#cc0000", "#ff4444", "#990000",
                                                   "#ff8888", "#660000"])
        fig.update_layout(**{k: v for k, v in THEME.items() if k not in ("xaxis", "yaxis")})
    else:
        fig = go.Figure(go.Scatter(
            x=x, y=y, mode="markers",
            marker=dict(color=ACCENT, size=5, opacity=0.6)
        ))
        fig.update_layout(title=title, xaxis_title=xlabel, yaxis_title=ylabel,
                          **{k: v for k, v in THEME.items() if k not in ("xaxis", "yaxis")})
    return apply_theme(fig)


def grouped_bar_chart(categories, series_dict, title="", xlabel="", ylabel=""):
    """series_dict: {series_name: [values...]}"""
    colors = ["#cc0000", "#555555", "#ff4444", "#777777"]
    fig = go.Figure()
    for i, (name, values) in enumerate(series_dict.items()):
        fig.add_trace(go.Bar(
            name=name, x=categories, y=values,
            marker_color=colors[i % len(colors)]
        ))
    fig.update_layout(barmode="group", title=title,
                      xaxis_title=xlabel, yaxis_title=ylabel,
                      **{k: v for k, v in THEME.items() if k not in ("xaxis", "yaxis")},
                      legend=dict(font=dict(color="#aaaaaa")))
    return apply_theme(fig)


def horizontal_bar_chart(categories, values, title="", xlabel=""):
    """Sorted horizontal bar for rankings."""
    sorted_pairs = sorted(zip(categories, values), key=lambda x: x[1])
    cats, vals = zip(*sorted_pairs) if sorted_pairs else ([], [])
    # Guard against empty vals before calling max()
    if vals:
        max_val = max(vals)
        colors = [ACCENT if v == max_val else SECONDARY for v in vals]
    else:
        colors = []
    fig = go.Figure(go.Bar(
        x=list(vals), y=list(cats), orientation="h",
        marker_color=colors,
        text=[f"₹{v/1e5:.1f}L" for v in vals],
        textposition="outside",
        textfont=dict(color="#ffffff")
    ))
    fig.update_layout(title=title, xaxis_title=xlabel,
                      **{k: v for k, v in THEME.items() if k not in ("xaxis", "yaxis")},
                      height=max(300, len(cats) * 32 + 80))
    return apply_theme(fig)


def funnel_chart(stages, values, title=""):
    fig = go.Figure(go.Funnel(
        y=stages, x=values,
        textinfo="value+percent initial",
        marker=dict(color=["#cc0000", "#aa0000", "#880000", "#660000", "#440000"]),
        connector=dict(line=dict(color="#333333"))
    ))
    fig.update_layout(title=title,
                      paper_bgcolor=THEME["paper_bgcolor"],
                      font=THEME["font"],
                      margin=dict(t=40, b=20, l=20, r=20))
    return fig
