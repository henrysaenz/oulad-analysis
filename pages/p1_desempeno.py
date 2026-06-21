"""Página 1 — Q1: Desempenho Acadêmico."""
import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

dash.register_page(__name__, path="/desempeno", name="Q1 — Desempenho", order=1)

from components.filters import filter_bar
from components.kpi_card import kpi_card
from data_loader import COLORS, RESULT_ORDER, df_master, findings

_LAYOUT = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1a2332"),
    hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#dee2e6"),
)

layout = html.Div([
    html.Div([
        html.H2("Q1 — Desempenho Acadêmico", className="page-title"),
        html.P("Como se distribuem os resultados finais? Apenas 47,2% aprovam; 1 em cada 3 abandona.",
               className="page-subtitle"),
    ], className="page-header"),
    filter_bar("p1"),

    dbc.Row([
        dbc.Col(kpi_card("Aprovação Global", f"{findings['p1_tasa_aprobacion_global']:.1f}%",
                         "#1d4ed8", "✅", "Pass + Distinction", "positive"), width=3),
        dbc.Col(kpi_card("Melhor Módulo", f"AAA ({findings['p1_modulo_mayor_aprobacion'][1]:.0f}%)",
                         "#1e3a8a", "🏆", "maior taxa de aprovação"), width=3),
        dbc.Col(kpi_card("Maior Evasão", "CCC (44,5%)",
                         "#dc2626", "⚠️", "16 pp acima da média", "negative"), width=3),
        dbc.Col(kpi_card("Total de Matrículas", "32.593",
                         "#1a2332", "📊", "7 módulos · 4 apresentações"), width=3),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Withdrawn representa 1 em cada 3 estudantes", className="chart-title"),
                    html.P("Distribuição global de resultados acadêmicos", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p1-bar-global", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=5,
        ),
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("CCC e DDD apresentam a maior proporção de evasão", className="chart-title"),
                    html.P("Composição 100% de resultados por módulo", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p1-stacked-module", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=7,
        ),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("GGG se destaca em Distinction (15,6%); CCC concentra a maior evasão (44,5%)", className="chart-title"),
                    html.P("Percentual de cada resultado por módulo", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p1-heatmap", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=12,
        ),
    ], className="g-3 mb-3"),

    html.Div([
        "A taxa global de aprovação (Pass + Distinction) é ",
        html.B(f"{findings['p1_tasa_aprobacion_global']:.1f}%"),
        ". Quase 1 em cada 3 estudantes (31,2%) desiste do curso. O módulo ",
        html.B("AAA"),
        " tem a maior aprovação (71%), enquanto ",
        html.B("CCC"),
        " tem a maior evasão (44,5%). ",
        html.B("GGG"),
        " combina baixa evasão (11,5%) com a maior distinção (15,6%).",
    ], className="insight-box"),
])


def _apply_filters(modules, presentations):
    dff = df_master.copy()
    if modules:       dff = dff[dff["code_module"].isin(modules)]
    if presentations: dff = dff[dff["code_presentation"].isin(presentations)]
    return dff


@callback(
    Output("p1-bar-global",      "figure"),
    Output("p1-stacked-module",  "figure"),
    Output("p1-heatmap",         "figure"),
    Input("p1-filter-module",        "value"),
    Input("p1-filter-presentation",  "value"),
)
def update_p1(modules, presentations):
    dff = _apply_filters(modules, presentations)
    total  = len(dff)
    counts = dff["resultado"].value_counts().reindex(RESULT_ORDER, fill_value=0)
    pcts   = (counts / total * 100).round(1)

    # ── 1. Barras horizontais por resultado ───────────────────────────────
    fig1 = go.Figure()
    for res in RESULT_ORDER:
        p = pcts[res]
        fig1.add_trace(go.Bar(
            x=[p], y=[res],
            orientation="h",
            name=res,
            marker_color=COLORS[res],
            marker_line_width=0,
            text=[f"  {p:.1f}%  (n={counts[res]:,})"],
            textposition="outside",
            textfont=dict(size=10),
            hovertemplate=f"<b>{res}</b><br>{p:.1f}% — n = {counts[res]:,}<extra></extra>",
        ))
    fig1.add_vline(x=25, line_dash="dot", line_color="#cbd5e1", line_width=1)
    fig1.update_layout(
        **_LAYOUT,
        title=dict(text=f"n = {total:,} matriculados",
                   font_size=11, x=0, xanchor="left", font_color="#64748b"),
        xaxis=dict(title="% de estudantes", range=[0, pcts.max() + 18],
                   showgrid=True, gridcolor="#f0f4f8",
                   showline=True, linecolor="#dee2e6", tickfont_size=11),
        yaxis=dict(categoryorder="array",
                   categoryarray=list(reversed(RESULT_ORDER)),
                   showgrid=False, showline=False, tickfont_size=12),
        showlegend=False,
        height=290,
    )

    # ── 2. Barras empilhadas 100% ─────────────────────────────────────────
    ct     = pd.crosstab(dff["code_module"], dff["resultado"]).reindex(columns=RESULT_ORDER, fill_value=0)
    totals = ct.sum(axis=1)
    ct_pct = ct.div(totals, axis=0) * 100
    order  = ct_pct["Withdrawn"].sort_values(ascending=False).index.tolist()

    fig2 = go.Figure()
    for res in RESULT_ORDER:
        vals = ct_pct.loc[order, res]
        fig2.add_trace(go.Bar(
            name=res,
            y=order,
            x=vals,
            orientation="h",
            marker_color=COLORS[res],
            marker_line_width=0,
            text=[f"{v:.0f}%" if v >= 8 else "" for v in vals],
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(size=9, color="white"),
            hovertemplate=f"<b>%{{y}} — {res}</b><br>%{{x:.1f}}%<extra></extra>",
        ))
    fig2.add_vline(x=50, line_dash="dot", line_color="#94a3b8", line_width=1)
    fig2.update_layout(
        **_LAYOUT,
        barmode="stack",
        xaxis=dict(title="% de estudantes", range=[0, 100],
                   ticksuffix="%", showgrid=False,
                   showline=True, linecolor="#dee2e6", tickfont_size=11),
        yaxis=dict(showgrid=False, showline=False, tickfont_size=12),
        legend=dict(orientation="h", y=-0.15, font_size=11),
        height=290,
    )

    # ── 3. Heatmap com escala semântica ──────────────────────────────────
    ct_h     = pd.crosstab(dff["code_module"], dff["resultado"]).reindex(columns=RESULT_ORDER, fill_value=0)
    ct_h_pct = ct_h.div(ct_h.sum(axis=1), axis=0) * 100
    text_mat = ct_h_pct.map(lambda v: f"{v:.1f}%").values

    fig3 = go.Figure(go.Heatmap(
        z=ct_h_pct.values,
        x=RESULT_ORDER,
        y=list(ct_h_pct.index),
        colorscale="RdBu",
        zmid=25,
        reversescale=True,
        showscale=True,
        colorbar=dict(
            title="% de estudantes",
            thickness=12,
            len=0.8,
            tickfont_size=10,
        ),
        text=text_mat,
        texttemplate="%{text}",
        textfont_size=11,
        hovertemplate="<b>%{y} — %{x}</b><br>%{z:.1f}%<extra></extra>",
    ))
    fig3.update_layout(
        **_LAYOUT,
        height=290,
        margin=dict(t=10, b=10, l=10, r=80),
        xaxis=dict(showgrid=False, tickfont_size=12, side="bottom"),
        yaxis=dict(showgrid=False, tickfont_size=12),
    )
    return fig1, fig2, fig3
