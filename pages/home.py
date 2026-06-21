"""Página 0 — Visão Geral (Home)."""
import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.graph_objects as go
from dash import dcc, html

dash.register_page(__name__, path="/", name="Visão Geral", order=0)

from components.kpi_card import kpi_card
from data_loader import COLORS, RESULT_ORDER, df_master, findings

_dist = findings["p1_dist_resultados"]
_m5   = findings["p5_metricas"]

_LAYOUT = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1a2332"),
    hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#dee2e6"),
)

# ── Donut mejorado (4 categorías = ok para donut) ────────────────────────
_fig_donut = go.Figure(go.Pie(
    labels=RESULT_ORDER,
    values=[_dist[r] for r in RESULT_ORDER],
    hole=0.58,
    marker=dict(
        colors=[COLORS[r] for r in RESULT_ORDER],
        line=dict(color="white", width=2),
    ),
    textinfo="label+percent",
    textfont=dict(size=12, family="Inter, sans-serif"),
    insidetextorientation="auto",
    hovertemplate="<b>%{label}</b><br>%{value:.1f}%<extra></extra>",
    sort=False,
))
_fig_donut.add_annotation(
    text="<b>32.593</b><br>matrículas",
    x=0.5, y=0.5, font_size=13, showarrow=False,
    font=dict(family="Inter, sans-serif", color="#1a2332"),
    align="center",
)
_fig_donut.update_layout(
    **_LAYOUT,
    title=dict(text="Apenas 47,2% aprovam (Pass + Distinction)",
               font_size=13, x=0.5, xanchor="center", y=0.97, font_color="#1a2332"),
    showlegend=True,
    legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center", font_size=11),
    margin=dict(t=48, b=10, l=10, r=10),
    height=340,
)

# ── Lollipop de aprovação por módulo ─────────────────────────────────────
_mod_items = sorted(_m5.items(), key=lambda x: x[1]["tasa_aprobacion"])
_global_avg = findings["p1_tasa_aprobacion_global"]

_fig_mod = go.Figure()
_fig_mod.add_vline(
    x=_global_avg, line_dash="dot", line_color="#94a3b8", line_width=1.5,
    annotation_text=f"Média {_global_avg:.1f}%",
    annotation_position="top right",
    annotation_font_size=10, annotation_font_color="#64748b",
)
for mod, v in _mod_items:
    color = "#1d4ed8" if v["tasa_aprobacion"] >= _global_avg else "#dc2626"
    _fig_mod.add_trace(go.Scatter(
        x=[_global_avg, v["tasa_aprobacion"]],
        y=[mod, mod],
        mode="lines",
        line=dict(color=color, width=1.8),
        showlegend=False,
    ))
for mod, v in _mod_items:
    color = "#1d4ed8" if v["tasa_aprobacion"] >= _global_avg else "#dc2626"
    _fig_mod.add_trace(go.Scatter(
        x=[v["tasa_aprobacion"]], y=[mod],
        mode="markers+text",
        marker=dict(size=12, color=color,
                    line=dict(color="white", width=1.5)),
        text=[f"{v['tasa_aprobacion']:.1f}%"],
        textposition="middle right",
        textfont=dict(size=10, color=color),
        showlegend=False,
        hovertemplate=f"<b>{mod}</b><br>Aprovação: {v['tasa_aprobacion']:.1f}%<br>n = {v['n_estudiantes']:,}<extra></extra>",
    ))
_fig_mod.update_layout(
    **_LAYOUT,
    title=dict(text="AAA (+24 pp acima da média) vs CCC (−9 pp)",
               font_size=13, x=0, xanchor="left", y=0.97, font_color="#1a2332"),
    height=340,
    margin=dict(t=48, b=20, l=10, r=60),
    xaxis=dict(title="Taxa de aprovação (%)", range=[25, 85],
               showgrid=True, gridcolor="#f0f4f8",
               showline=True, linecolor="#dee2e6", tickfont_size=11),
    yaxis=dict(showgrid=False, showline=False, tickfont_size=12),
)

# ── Heatmap módulo × resultado — escala por columna ──────────────────────
_hm_rows = {}
for mod, v in _m5.items():
    _hm_rows[mod] = {
        "Distinction": v["tasa_distincion"],
        "Pass": v["tasa_aprobacion"] - v["tasa_distincion"],
        "Fail": v["tasa_reprobacion"],
        "Withdrawn": v["tasa_retiro"],
    }
_hm_df = pd.DataFrame(_hm_rows).T[RESULT_ORDER]

# Normalizar por COLUMNA (cada resultado comparado entre módulos)
_hm_norm = (_hm_df - _hm_df.min()) / (_hm_df.max() - _hm_df.min() + 1e-9)
# Invertir Fail + Withdrawn (más alto = peor)
_hm_norm["Fail"]      = 1 - _hm_norm["Fail"]
_hm_norm["Withdrawn"] = 1 - _hm_norm["Withdrawn"]

_fig_hm = go.Figure(go.Heatmap(
    z=_hm_df.values,
    x=RESULT_ORDER,
    y=list(_hm_df.index),
    colorscale=[
        [0.0,  "#fef2f2"],
        [0.25, "#fca5a5"],
        [0.5,  "#f8faff"],
        [0.75, "#93c5fd"],
        [1.0,  "#1d4ed8"],
    ],
    text=_hm_df.map(lambda v: f"{v:.1f}%").values,
    texttemplate="%{text}",
    textfont_size=11,
    showscale=False,
    hovertemplate="<b>%{y} — %{x}</b><br>%{z:.1f}%<extra></extra>",
))
_fig_hm.update_layout(
    **_LAYOUT,
    title=dict(text="GGG tem a menor evasão (11,5%) · CCC a maior (44,5%)",
               font_size=13, x=0, xanchor="left", y=0.97, font_color="#1a2332"),
    height=280,
    margin=dict(t=48, b=10, l=10, r=10),
    xaxis=dict(showgrid=False, tickfont_size=12),
    yaxis=dict(showgrid=False, tickfont_size=12),
)

# ── Layout ────────────────────────────────────────────────────────────────
layout = html.Div([
    html.Div([
        html.H2("Visão Geral — OULAD", className="page-title"),
        html.P(
            "Open University Learning Analytics Dataset · 32.593 matrículas · "
            "7 módulos · 4 apresentações · ~10,66M cliques no AVA",
            className="page-subtitle",
        ),
    ], className="page-header"),

    dbc.Row([
        dbc.Col(kpi_card("Total de Matrículas", "32.593", "#1a2332", "📊"), width=True),
        dbc.Col(kpi_card("Aprovação Global", f"{findings['p1_tasa_aprobacion_global']:.1f}%",
                         "#1d4ed8", "✅", "Pass + Distinction", "positive"), width=True),
        dbc.Col(kpi_card("Evasão Global", f"{_dist['Withdrawn']:.1f}%",
                         "#dc2626", "🚪", "Withdrawn", "negative"), width=True),
        dbc.Col(kpi_card("Distinção", f"{_dist['Distinction']:.1f}%",
                         "#1e3a8a", "⭐", "Distinction"), width=True),
        dbc.Col(kpi_card("Reprovação", f"{_dist['Fail']:.1f}%",
                         "#f87171", "⚠️", "Fail"), width=True),
    ], className="g-3 mb-4"),

    dbc.Row([
        dbc.Col(html.Div(dcc.Loading(dcc.Graph(figure=_fig_donut, config={"displayModeBar": False}), type="circle", color="#1d4ed8"), className="chart-card"), width=5),
        dbc.Col(html.Div(dcc.Loading(dcc.Graph(figure=_fig_mod,   config={"displayModeBar": False}), type="circle", color="#1d4ed8"), className="chart-card"), width=7),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(html.Div(dcc.Loading(dcc.Graph(figure=_fig_hm, config={"displayModeBar": False}), type="circle", color="#1d4ed8"), className="chart-card"), width=12),
    ], className="g-3 mb-3"),

    html.Div([
        html.B("AAA"),
        f" tem a maior taxa de aprovação ({findings['p1_modulo_mayor_aprobacion'][1]:.0f}%). ",
        html.B("CCC"),
        " tem a maior evasão (44,5%). Apenas ",
        html.B(f"{findings['p1_tasa_aprobacion_global']:.1f}%"),
        " dos estudantes aprovam. 1 em cada 3 abandona o curso.",
    ], className="insight-box"),

    dbc.Row([
        dbc.Col(dbc.Button("📊 Desempenho", href="/desempeno", color="primary", outline=True, size="sm"), width="auto"),
        dbc.Col(dbc.Button("🖱️ Engajamento AVA", href="/vle", color="success", outline=True, size="sm"), width="auto"),
        dbc.Col(dbc.Button("🚪 Evasão", href="/evasion", color="danger", outline=True, size="sm"), width="auto"),
        dbc.Col(dbc.Button("🔵 Segmentação", href="/clusters", color="info", outline=True, size="sm"), width="auto"),
    ], className="g-2 mt-3"),
])
