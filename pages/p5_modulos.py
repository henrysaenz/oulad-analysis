"""Página 5 — Q5: Comparação de Módulos."""
import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import dash_table, dcc, html

dash.register_page(__name__, path="/modulos", name="Q5 — Módulos", order=5)

from components.kpi_card import kpi_card
from data_loader import findings

_LAYOUT = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1a2332"),
    hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#dee2e6"),
)

_m5   = findings["p5_metricas"]
_rows = [
    {
        "Módulo":        m,
        "Aprovação %":   round(v["tasa_aprobacion"], 1),
        "Evasão %":      round(v["tasa_retiro"], 1),
        "Distinção %":   round(v["tasa_distincion"], 1),
        "Reprovação %":  round(v["tasa_reprobacion"], 1),
        "Nota média":    round(v["score_promedio"], 1),
        "Cliques médios": round(v["clicks_promedio"]),
        "N":             v["n_estudiantes"],
    }
    for m, v in _m5.items()
]
_df_table = pd.DataFrame(_rows)
_global_aprob   = sum(v["tasa_aprobacion"] * v["n_estudiantes"] for v in _m5.values()) / sum(v["n_estudiantes"] for v in _m5.values())
_global_evasion = sum(v["tasa_retiro"]     * v["n_estudiantes"] for v in _m5.values()) / sum(v["n_estudiantes"] for v in _m5.values())


# ── Estilo condicional da tabela ─────────────────────────────────────────
def _heat_col(col, lo_good: bool = False):
    vals = _df_table[col].values
    hi, lo = max(vals), min(vals)
    styles = []
    for i, v in enumerate(vals):
        t = (v - lo) / (hi - lo + 1e-9)
        if lo_good:
            t = 1 - t
        r = int(248 - t * 80)
        g = int(215 + t * 40)
        b = int(180 - t * 60)
        styles.append({
            "if": {"row_index": i, "column_id": col},
            "backgroundColor": f"rgb({r},{g},{b})",
            "color": "#1a2332",
        })
    return styles


_style_cond = (
    _heat_col("Aprovação %",  lo_good=False) +
    _heat_col("Evasão %",     lo_good=True) +
    _heat_col("Nota média",   lo_good=False) +
    _heat_col("Distinção %",  lo_good=False)
)

# ── Lollipop: evasão vs média ────────────────────────────────────────────
_df_lp = _df_table.sort_values("Evasão %")

_fig_lollipop = go.Figure()
_fig_lollipop.add_vline(
    x=_global_evasion, line_dash="dot", line_color="#94a3b8", line_width=1.5,
    annotation_text=f"Média {_global_evasion:.1f}%",
    annotation_position="top right",
    annotation_font=dict(size=10, color="#64748b"),
)
for _, row in _df_lp.iterrows():
    color = "#dc2626" if row["Evasão %"] > _global_evasion else "#1d4ed8"
    _fig_lollipop.add_trace(go.Scatter(
        x=[_global_evasion, row["Evasão %"]], y=[row["Módulo"], row["Módulo"]],
        mode="lines", line=dict(color=color, width=2), showlegend=False,
    ))
for _, row in _df_lp.iterrows():
    color = "#dc2626" if row["Evasão %"] > _global_evasion else "#1d4ed8"
    _fig_lollipop.add_trace(go.Scatter(
        x=[row["Evasão %"]], y=[row["Módulo"]],
        mode="markers+text",
        marker=dict(size=13, color=color, line=dict(color="white", width=1.5)),
        text=[f"{row['Evasão %']:.1f}%"],
        textposition="middle right",
        textfont=dict(size=10, color=color),
        showlegend=False,
        hovertemplate=f"<b>{row['Módulo']}</b><br>Evasão: {row['Evasão %']:.1f}%<br>n = {row['N']:,}<extra></extra>",
    ))
_fig_lollipop.update_layout(
    **_LAYOUT,
    title=dict(text="CCC e DDD superam a média de evasão; GGG a mais baixa",
               font_size=12, x=0, xanchor="left", font_color="#1a2332"),
    height=320,
    margin=dict(t=40, b=20, l=10, r=70),
    xaxis=dict(title="Taxa de evasão (%)", range=[0, 55],
               showgrid=True, gridcolor="#f0f4f8",
               showline=True, linecolor="#dee2e6"),
    yaxis=dict(showgrid=False, showline=False, tickfont_size=12),
)

# ── Scatter aprovação vs cliques ─────────────────────────────────────────
_colors_scatter = [
    "#1d4ed8" if v >= _global_aprob else "#dc2626"
    for v in _df_table["Aprovação %"]
]
_fig_scatter = go.Figure()
_fig_scatter.add_hline(
    y=_global_aprob, line_dash="dot", line_color="#94a3b8", line_width=1.5,
    annotation_text=f"Média aprovação {_global_aprob:.1f}%",
    annotation_position="top right",
    annotation_font_size=10, annotation_font_color="#64748b",
)
_fig_scatter.add_trace(go.Scatter(
    x=_df_table["Cliques médios"],
    y=_df_table["Aprovação %"],
    mode="markers+text",
    marker=dict(
        size=[n / 180 for n in _df_table["N"]],
        color=_colors_scatter,
        line=dict(color="white", width=1.5),
        opacity=0.85,
    ),
    text=_df_table["Módulo"],
    textposition="top center",
    textfont=dict(size=11, color="#1a2332"),
    customdata=_df_table[["Evasão %", "Nota média", "N"]].values,
    hovertemplate=(
        "<b>%{text}</b><br>"
        "Aprovação: %{y:.1f}%<br>"
        "Cliques médios: %{x:,}<br>"
        "Evasão: %{customdata[0]:.1f}%<br>"
        "Nota: %{customdata[1]:.1f}<br>"
        "n = %{customdata[2]:,}<extra></extra>"
    ),
))
_fig_scatter.update_layout(
    **_LAYOUT,
    title=dict(text="AAA lidera em aprovação; GGG combina alta aprovação com menos cliques",
               font_size=12, x=0, xanchor="left", font_color="#1a2332"),
    height=320,
    margin=dict(t=40, b=30, l=10, r=10),
    xaxis=dict(title="Cliques médios por estudante",
               showgrid=True, gridcolor="#f0f4f8",
               showline=True, linecolor="#dee2e6"),
    yaxis=dict(title="Taxa de aprovação (%)",
               showgrid=True, gridcolor="#f0f4f8"),
)

# ── Heatmap normalizado ──────────────────────────────────────────────────
_hm_cols = ["Aprovação %", "Evasão %", "Nota média", "Cliques médios", "Distinção %"]
_hm_df   = _df_table.set_index("Módulo")[_hm_cols]
_hm_norm = (_hm_df - _hm_df.min()) / (_hm_df.max() - _hm_df.min() + 1e-9)
_hm_norm["Evasão %"] = 1 - _hm_norm["Evasão %"]

_fig_hm = go.Figure(go.Heatmap(
    z=_hm_norm.values,
    x=list(_hm_norm.columns),
    y=list(_hm_norm.index),
    colorscale="RdYlGn",
    zmid=0.5,
    showscale=True,
    colorbar=dict(
        title=dict(text="Desempenho<br>relativo", font_size=10),
        thickness=10, len=0.8, tickfont_size=9,
        tickvals=[0, 0.5, 1],
        ticktext=["Baixo", "Médio", "Alto"],
    ),
    text=_hm_df.map(
        lambda v: f"{v:.1f}%" if isinstance(v, float) else f"{v:,}"
    ).values,
    texttemplate="%{text}",
    textfont_size=10,
    hovertemplate="<b>%{y} — %{x}</b><br>Valor: %{text}<br>Desempenho relativo: %{z:.2f}<extra></extra>",
))
_fig_hm.update_layout(
    **_LAYOUT,
    height=290,
    margin=dict(t=10, b=10, l=10, r=80),
    xaxis=dict(showgrid=False, tickfont_size=11),
    yaxis=dict(showgrid=False, tickfont_size=12),
)

# ── Layout ────────────────────────────────────────────────────────────────
layout = html.Div([
    html.Div([
        html.H2("Q5 — Comparação de Módulos", className="page-title"),
        html.P("Quais módulos têm maior aprovação e menor evasão? GGG e AAA lideram; CCC e DDD são os mais críticos.",
               className="page-subtitle"),
    ], className="page-header"),

    dbc.Row([
        dbc.Col(kpi_card("Maior aprovação",  "AAA (71,0%)", "#1d4ed8", "🏆", "+24 pp acima da média", "positive"), width=3),
        dbc.Col(kpi_card("Maior evasão",     "CCC (44,5%)", "#dc2626", "⚠️", "+13 pp acima da média", "negative"), width=3),
        dbc.Col(kpi_card("Menor evasão",     "GGG (11,5%)", "#1e3a8a", "✅", "−20 pp abaixo da média", "positive"), width=3),
        dbc.Col(kpi_card("Maior distinção",  "GGG (15,6%)", "#b45309", "⭐", "+6 pp acima da média",  "positive"), width=3),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Tabela comparativa — ordenável por qualquer métrica", className="chart-title"),
                    html.P("Verde = melhor desempenho relativo por coluna", className="chart-subtitle"),
                ], className="chart-card-header"),
                dash_table.DataTable(
                    data=_df_table.to_dict("records"),
                    columns=[
                        {"name": c, "id": c, "type": "numeric",
                         "format": {"specifier": ".1f"} if "%" in c or c == "Nota média" else {}}
                        for c in _df_table.columns
                    ],
                    sort_action="native",
                    style_table={"overflowX": "auto"},
                    style_cell={
                        "textAlign": "center",
                        "padding": "9px 10px",
                        "fontSize": "0.82rem",
                        "fontFamily": "Inter, sans-serif",
                        "border": "1px solid #f1f5f9",
                    },
                    style_header={
                        "backgroundColor": "#1e293b",
                        "color": "#e2e8f0",
                        "fontWeight": "700",
                        "fontSize": "0.76rem",
                        "textAlign": "center",
                        "padding": "10px 10px",
                        "letterSpacing": "0.04em",
                        "textTransform": "uppercase",
                    },
                    style_data_conditional=_style_cond,
                    style_data={"backgroundColor": "white"},
                    page_size=10,
                ),
            ], className="chart-card"),
            width=12,
        ),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("CCC tem 13 pp de evasão acima da média; GGG tem 20 pp abaixo", className="chart-title"),
                    html.P("Evasão por módulo vs média global (linha pontilhada)", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(figure=_fig_lollipop, config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Volume de cliques não garante alta aprovação (GGG: poucos cliques, alta aprovação)", className="chart-title"),
                    html.P("Aprovação vs cliques médios · tamanho = n de estudantes", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(figure=_fig_scatter, config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("GGG domina em quase todas as métricas; CCC é o mais fraco", className="chart-title"),
                    html.P("Desempenho relativo normalizado (verde = melhor, vermelho = pior)", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(figure=_fig_hm, config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=12,
        ),
    ], className="g-3 mb-3"),

    html.Div([
        html.B("GGG"),
        " se destaca pela menor evasão (11,5%) e maior taxa de distinção (15,6%). ",
        html.B("AAA"),
        " lidera em aprovação (71%) mas tem a menor amostra (n=748). ",
        html.B("CCC"),
        " é o módulo mais crítico: 44,5% de evasão e a nota mais baixa (67,1).",
    ], className="insight-box"),
])
