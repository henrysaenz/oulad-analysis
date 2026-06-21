"""Página 4 — Q4: Evasão do Curso."""
import dash
import dash_bootstrap_components as dbc
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

dash.register_page(__name__, path="/evasion", name="Q4 — Evasão", order=4)

from components.filters import filter_bar
from components.kpi_card import kpi_card
from data_loader import df_master, findings

_LAYOUT = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1a2332"),
    margin=dict(t=30, b=30, l=10, r=10),
    hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#dee2e6"),
)

_MED = findings["p4_mediana_dia_retiro"]
_P30 = findings["p4_pct_30d"]
_P90 = findings["p4_pct_90d"]
_P180 = findings["p4_pct_180d"]

layout = html.Div([
    html.Div([
        html.H2("Q4 — Evasão do Curso", className="page-title"),
        html.P(
            f"Metade dos evadidos abandona antes do dia {_MED:.0f} — "
            f"{_P30:.0f}% nos primeiros 30 dias. A janela crítica de intervenção é o primeiro mês.",
            className="page-subtitle",
        ),
    ], className="page-header"),
    filter_bar("p4"),

    dbc.Row([
        dbc.Col(kpi_card("Total de Evadidos", "10.156",
                         "#dc2626", "🚪", "31,2% do total", "negative"), width=3),
        dbc.Col(kpi_card("Mediana de evasão", f"Dia {_MED:.0f}",
                         "#b45309", "📅", "~4 semanas do início"), width=3),
        dbc.Col(kpi_card("% nos primeiros 30 dias", f"{_P30:.1f}%",
                         "#dc2626", "⏱️", "evasão precoce crítica", "negative"), width=3),
        dbc.Col(kpi_card("Módulo mais afetado", "CCC",
                         "#64748b", "⚠️", "44,5% de evasão"), width=3),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P(f"{_P30:.0f}% abandona nos primeiros 30 dias — pico nas semanas 1-4", className="chart-title"),
                    html.P("Distribuição do dia de evasão com marcos principais", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p4-hist", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=12,
        ),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P(f"{_P90:.0f}% evadiu antes do dia 90 — apenas {100-_P90:.0f}% persiste", className="chart-title"),
                    html.P("Curva acumulada de evasão com marcos de intervenção", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p4-cdf", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("CCC concentra a evasão mais precoce (menor mediana)", className="chart-title"),
                    html.P("Distribuição do dia de evasão por módulo", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p4-box-mod", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
    ], className="g-3 mb-3"),

    html.Div([
        "A ",
        html.B("metade dos evadidos"),
        f" abandona nos primeiros {_MED:.0f} dias (mediana). "
        f"{_P90:.0f}% já evadiu antes do dia 90. "
        "O módulo com evasão mais precoce é ",
        html.B(f"CCC (mediana dia {findings['p4_modulo_abandono_temprano'][1]:.0f})"),
        ". As intervenções de retenção devem se concentrar no ",
        html.B("primeiro mês"),
        " do curso para maior impacto.",
    ], className="insight-box"),
])


def _get_withdrawn(modules, presentations):
    dff = df_master[df_master["resultado"] == "Withdrawn"].copy()
    if modules:       dff = dff[dff["code_module"].isin(modules)]
    if presentations: dff = dff[dff["code_presentation"].isin(presentations)]
    return dff.dropna(subset=["dias_hasta_retiro"])


@callback(
    Output("p4-hist",    "figure"),
    Output("p4-cdf",     "figure"),
    Output("p4-box-mod", "figure"),
    Input("p4-filter-module",        "value"),
    Input("p4-filter-presentation",  "value"),
)
def update_p4(modules, presentations):
    dfw = _get_withdrawn(modules, presentations)

    # ── 1. Histograma com área sombreada ──────────────────────────────────
    fig1 = go.Figure()
    fig1.add_vrect(
        x0=0, x1=30, fillcolor="#fee2e2", opacity=0.4,
        layer="below", line_width=0,
        annotation_text="Zona crítica", annotation_position="top left",
        annotation_font=dict(size=10, color="#dc2626"),
    )
    fig1.add_trace(go.Histogram(
        x=dfw["dias_hasta_retiro"],
        nbinsx=60,
        marker_color="#dc2626",
        marker_line_color="white",
        marker_line_width=0.3,
        opacity=0.85,
        hovertemplate="Dia %{x}: %{y} estudantes<extra></extra>",
        name="Evadidos",
    ))
    for day, lbl, col in [(_MED, f"Mediana: dia {_MED:.0f}", "#1e293b"),
                           (90,   "Dia 90",   "#94a3b8"),
                           (180,  "Dia 180",  "#94a3b8")]:
        fig1.add_vline(
            x=day, line_dash="dash" if day > _MED else "dot",
            line_color=col, line_width=1.5,
            annotation_text=lbl, annotation_position="top right",
            annotation_font=dict(size=10, color=col),
        )
    fig1.update_layout(
        **_LAYOUT,
        height=310,
        xaxis=dict(title="Dia de evasão desde o início do módulo",
                   showgrid=False, showline=True, linecolor="#dee2e6"),
        yaxis=dict(title="Número de estudantes",
                   showgrid=True, gridcolor="#f0f4f8", zeroline=False),
        showlegend=False,
    )

    # ── 2. Curva CDF ──────────────────────────────────────────────────────
    sorted_d = np.sort(dfw["dias_hasta_retiro"].values)
    cdf      = np.arange(1, len(sorted_d) + 1) / len(sorted_d) * 100

    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=sorted_d, y=cdf,
        mode="lines",
        line=dict(color="#dc2626", width=2.5),
        fill="tozeroy",
        fillcolor="rgba(220,38,38,0.08)",
        name="CDF evasão",
        hovertemplate="Dia %{x}: %{y:.1f}% acumulado<extra></extra>",
    ))
    for day, pct in [(30, _P30), (90, _P90), (180, _P180)]:
        fig2.add_annotation(
            x=day, y=pct,
            text=f"Dia {day}<br><b>{pct:.0f}%</b>",
            showarrow=True, arrowhead=2, arrowsize=0.8,
            arrowcolor="#64748b", ax=30, ay=-30,
            font=dict(size=10, color="#1a2332"),
            bgcolor="rgba(255,255,255,0.9)",
            bordercolor="#dee2e6", borderwidth=1, borderpad=4,
        )
    fig2.update_layout(
        **_LAYOUT,
        height=310,
        xaxis=dict(title="Dia do curso",
                   showgrid=False, showline=True, linecolor="#dee2e6"),
        yaxis=dict(title="% acumulado de evadidos",
                   range=[0, 105], ticksuffix="%",
                   showgrid=True, gridcolor="#f0f4f8"),
        showlegend=False,
    )

    # ── 3. Boxplot por módulo ─────────────────────────────────────────────
    medians = (
        dfw.groupby("code_module")["dias_hasta_retiro"]
        .median()
        .sort_values()
        .index.tolist()
    )
    mod_colors = {m: "#dc2626" if i < len(medians)//2 else "#f87171"
                  for i, m in enumerate(medians)}

    fig3 = px.box(
        dfw, y="code_module", x="dias_hasta_retiro",
        orientation="h",
        points=False,
        category_orders={"code_module": medians},
        labels={"dias_hasta_retiro": "Dias até evasão", "code_module": "Módulo"},
    )
    for trace in fig3.data:
        mod = trace.name
        trace.update(
            marker_color=mod_colors.get(mod, "#dc2626"),
            line_color=mod_colors.get(mod, "#dc2626"),
            fillcolor=mod_colors.get(mod, "#dc2626"),
            opacity=0.7,
        )
    fig3.update_layout(
        **_LAYOUT,
        height=310,
        xaxis=dict(title="Dias até evasão",
                   showgrid=True, gridcolor="#f0f4f8", zeroline=False),
        yaxis=dict(showgrid=False, tickfont_size=12),
        showlegend=False,
    )
    return fig1, fig2, fig3
