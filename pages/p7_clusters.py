"""Página 7 — Q7: Segmentação K-Means."""
import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

dash.register_page(__name__, path="/clusters", name="Q7 — Segmentação", order=7)

from components.kpi_card import kpi_card
from data_loader import CLUSTER_COLORS, COLORS, RESULT_ORDER, df_master, findings

_LAYOUT = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1a2332"),
    hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#dee2e6"),
)

_profiles = {p["cluster"]: p for p in findings["p7_perfil"]}

_CLUSTER_DESC = {
    0: "Desempenho regular · atividade média",
    1: "Em risco · 37% evasão · nota 45,5",
    2: "Alto desempenho · 27,7% distinção",
    3: "IMD baixo · contexto desfavorável",
}
_CLUSTER_LABEL = {
    0: "C0 — Regular",
    1: "C1 — Em risco",
    2: "C2 — Alto desempenho",
    3: "C3 — IMD baixo",
}
_DELTA = {0: "", 1: "negative", 2: "positive", 3: ""}


layout = html.Div([
    html.Div([
        html.H2("Q7 — Segmentação K-Means (K=4)", className="page-title"),
        html.P(
            f"Cluster 1 (Em risco): 4.307 estudantes com nota 45,5, apenas 521 cliques e 37% de evasão. "
            f"PCA explica {findings['p7_pca_var']*100:.1f}% da variância.",
            className="page-subtitle",
        ),
    ], className="page-header"),

    dbc.Row([
        dbc.Col(
            kpi_card(
                _CLUSTER_LABEL[c],
                f"N = {_profiles[c]['n']:,}",
                CLUSTER_COLORS[c],
                "🔵" if c == 0 else "🔴" if c == 1 else "🟢" if c == 2 else "🟠",
                _CLUSTER_DESC[c],
                _DELTA[c],
            ),
            width=3,
        )
        for c in range(4)
    ], className="g-3 mb-3"),

    dbc.Card(dbc.CardBody(dbc.Row([
        dbc.Col([
            html.Label("Destacar cluster", style={"fontSize": "0.78rem", "fontWeight": "600"}),
            dcc.Dropdown(
                id="p7-filter-cluster",
                options=[{"label": f"C{c} — {_CLUSTER_DESC[c]}", "value": c} for c in range(4)],
                placeholder="Todos os clusters",
                clearable=True,
                style={"fontSize": "0.83rem"},
            ),
        ], width=5),
        dbc.Col([
            html.Label("Colorir por", style={"fontSize": "0.78rem", "fontWeight": "600"}),
            dcc.RadioItems(
                id="p7-color-by",
                options=[
                    {"label": "  Cluster",          "value": "cluster"},
                    {"label": "  Resultado final",   "value": "resultado"},
                ],
                value="cluster",
                inline=True,
                inputStyle={"marginRight": "4px"},
                style={"fontSize": "0.83rem"},
            ),
        ], width=5),
    ])), className="filter-bar mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Cluster 1 (vermelho) forma nuvem densa em PC1 baixo — baixa atividade", className="chart-title"),
                    html.P("Projeção PCA 2D de 32k estudantes (amostra 8k para visualização)", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p7-pca", config={"displayModeBar": True}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=8,
        ),
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Cluster 1 tem 37% Withdrawn vs 1,4% no Cluster 2", className="chart-title"),
                    html.P("Distribuição de resultados por cluster (100%)", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p7-dist-bar", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=4,
        ),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Cluster 2 domina em cliques, nota e dias ativos; Cluster 3 tem o menor IMD", className="chart-title"),
                    html.P("Perfil normalizado por 5 dimensões (1 = máximo entre clusters)", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p7-radar", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Cluster 1 tem nota 45,5 — quase metade da nota do Cluster 2", className="chart-title"),
                    html.P("Nota média e cliques médios por cluster", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p7-metrics", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
    ], className="g-3 mb-3"),

    html.Div([
        html.B("Cluster 1 (Em risco): "),
        f"{_profiles[1]['n']:,} estudantes com nota média {_profiles[1]['score_medio']:.1f}, "
        f"apenas {_profiles[1]['clicks_medios']:.0f} cliques médios e {_profiles[1]['Withdrawn']:.0f}% de evasão. "
        "São os candidatos prioritários a intervenção pedagógica. ",
        html.B("Cluster 2 (Alto desempenho): "),
        f"{_profiles[2]['n']:,} estudantes com {_profiles[2]['clicks_medios']:,.0f} cliques médios, "
        f"nota {_profiles[2]['score_medio']:.1f} e {_profiles[2]['Distinction']:.1f}% de distinção.",
    ], className="insight-box"),
])


@callback(
    Output("p7-pca",      "figure"),
    Output("p7-dist-bar", "figure"),
    Output("p7-radar",    "figure"),
    Output("p7-metrics",  "figure"),
    Input("p7-filter-cluster", "value"),
    Input("p7-color-by",       "value"),
)
def update_p7(highlight_cluster, color_by):
    dff = df_master.copy()
    dff["cluster_str"] = dff["cluster"].astype(str)

    # ── PCA scatter ──────────────────────────────────────────────────────
    sample = dff.sample(min(8000, len(dff)), random_state=42)

    if color_by == "cluster":
        color_col = "cluster_str"
        color_map  = {str(c): CLUSTER_COLORS[c] for c in range(4)}
        cat_order  = {"cluster_str": [str(c) for c in range(4)]}
        legend_title = "Cluster"
    else:
        color_col = "resultado"
        color_map  = COLORS
        cat_order  = {"resultado": RESULT_ORDER}
        legend_title = "Resultado"

    fig_pca = px.scatter(
        sample, x="pc1", y="pc2",
        color=color_col,
        color_discrete_map=color_map,
        category_orders=cat_order,
        opacity=0.4,
        labels={"pc1": f"PC1 ({findings['p7_pca_var']*100:.1f}% var.)",
                "pc2": "PC2", color_col: legend_title},
        hover_data={"cluster_str": True, "resultado": True,
                    "clicks_totales": ":.0f", "score_promedio": ":.1f"},
    )
    if highlight_cluster is not None:
        mask = sample["cluster"] == highlight_cluster
        fig_pca.add_trace(go.Scatter(
            x=sample[mask]["pc1"], y=sample[mask]["pc2"],
            mode="markers",
            marker=dict(size=6, color=CLUSTER_COLORS[highlight_cluster],
                        line=dict(color="white", width=1)),
            name=f"C{highlight_cluster} destacado",
            opacity=0.9,
        ))
    fig_pca.update_traces(marker_size=4, selector=dict(mode="markers"))
    fig_pca.update_traces(marker_line_width=0)
    fig_pca.update_layout(
        **_LAYOUT,
        height=430,
        xaxis=dict(showgrid=True, gridcolor="#f0f4f8", zeroline=False,
                   showline=True, linecolor="#dee2e6"),
        yaxis=dict(showgrid=True, gridcolor="#f0f4f8", zeroline=False),
        legend=dict(orientation="h", y=1.06, font_size=11),
    )

    # ── Barras distribuição resultado por cluster ─────────────────────────
    ct = (
        dff.groupby(["cluster", "resultado"])
        .size().reset_index(name="n")
    )
    totals = ct.groupby("cluster")["n"].transform("sum")
    ct["pct"] = ct["n"] / totals * 100

    fig_dist = go.Figure()
    for res in RESULT_ORDER:
        sub = ct[ct["resultado"] == res]
        fig_dist.add_trace(go.Bar(
            name=res,
            y=[f"C{c}" for c in sub["cluster"]],
            x=sub["pct"],
            orientation="h",
            marker_color=COLORS[res],
            marker_line_width=0,
            text=[f"{v:.0f}%" if v >= 7 else "" for v in sub["pct"]],
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(size=9, color="white"),
            hovertemplate=f"<b>%{{y}} — {res}</b><br>%{{x:.1f}}%<extra></extra>",
        ))
    fig_dist.update_layout(
        **_LAYOUT,
        barmode="stack",
        height=430,
        xaxis=dict(range=[0, 100], ticksuffix="%",
                   showgrid=False, showline=True, linecolor="#dee2e6"),
        yaxis=dict(showgrid=False, showline=False),
        legend=dict(orientation="h", y=1.06, font_size=10),
    )

    # ── Radar chart ──────────────────────────────────────────────────────
    radar_feats  = ["clicks_medios", "score_medio", "dias_activos_medios", "imd_media", "educacion_media"]
    radar_labels = ["Cliques", "Nota", "Dias ativos", "IMD", "Escolaridade"]
    feat_vals = {f: [_profiles[c][f] for c in range(4)] for f in radar_feats}
    feat_max  = {f: max(vs) if max(vs) > 0 else 1 for f, vs in feat_vals.items()}

    fig_radar = go.Figure()
    theta_full = radar_labels + [radar_labels[0]]
    fig_radar.add_trace(go.Scatterpolar(
        r=[0.5] * len(theta_full),
        theta=theta_full,
        mode="lines",
        line=dict(color="#cbd5e1", width=1, dash="dot"),
        showlegend=False,
        hoverinfo="skip",
        name="",
    ))
    for c in range(4):
        vals = [_profiles[c][f] / feat_max[f] for f in radar_feats]
        vals.append(vals[0])
        fig_radar.add_trace(go.Scatterpolar(
            r=vals,
            theta=theta_full,
            fill="toself",
            name=_CLUSTER_LABEL[c],
            line=dict(color=CLUSTER_COLORS[c], width=2),
            fillcolor=CLUSTER_COLORS[c],
            opacity=0.18,
            hovertemplate=f"<b>{_CLUSTER_LABEL[c]}</b><br>%{{theta}}: %{{r:.2f}}<extra></extra>",
        ))
    fig_radar.update_layout(
        **_LAYOUT,
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 1.05],
                            tickfont_size=9, gridcolor="#f0f4f8"),
            angularaxis=dict(tickfont_size=11),
        ),
        height=390,
        margin=dict(t=20, b=20, l=30, r=30),
        legend=dict(orientation="h", y=-0.08, font_size=10),
    )

    # ── Barras métricas agrupadas ─────────────────────────────────────────
    fig_met = go.Figure()
    fig_met.add_trace(go.Bar(
        name="Nota média",
        x=[f"C{c}" for c in range(4)],
        y=[_profiles[c]["score_medio"] for c in range(4)],
        marker_color=[CLUSTER_COLORS[c] for c in range(4)],
        marker_line_width=0,
        text=[f"{_profiles[c]['score_medio']:.1f}" for c in range(4)],
        textposition="outside",
        textfont_size=11,
        hovertemplate="<b>%{x}</b><br>Nota: %{y:.1f}<extra></extra>",
    ))
    fig_met.add_trace(go.Scatter(
        x=[f"C{c}" for c in range(4)],
        y=[_profiles[c]["clicks_medios"] for c in range(4)],
        mode="markers+lines",
        name="Cliques médios",
        yaxis="y2",
        marker=dict(size=10, color=[CLUSTER_COLORS[c] for c in range(4)],
                    symbol="diamond", line=dict(color="white", width=1)),
        line=dict(color="#94a3b8", width=1.5, dash="dot"),
        hovertemplate="<b>%{x}</b><br>Cliques: %{y:,.0f}<extra></extra>",
    ))
    fig_met.add_hline(
        y=sum(_profiles[c]["score_medio"] for c in range(4)) / 4,
        line_dash="dot", line_color="#94a3b8", line_width=1.5,
        annotation_text="Nota média", annotation_position="top right",
        annotation_font_size=9, annotation_font_color="#64748b",
    )
    fig_met.update_layout(
        **_LAYOUT,
        height=390,
        xaxis=dict(showgrid=False, tickfont_size=12),
        yaxis=dict(title="Nota média",
                   showgrid=True, gridcolor="#f0f4f8", range=[0, 100]),
        yaxis2=dict(title="Cliques médios", overlaying="y", side="right",
                    showgrid=False, tickfont_size=10,
                    titlefont=dict(size=10)),
        legend=dict(orientation="h", y=1.06, font_size=10),
        barmode="group",
    )
    return fig_pca, fig_dist, fig_radar, fig_met
