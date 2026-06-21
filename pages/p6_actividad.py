"""Página 6 — Q6: Atividade Temporal no AVA."""
import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

dash.register_page(__name__, path="/actividad", name="Q6 — Atividade AVA", order=6)

from components.kpi_card import kpi_card
from data_loader import COLORS, RESULT_ORDER, TOP_ACTS, df_composition, df_weekly, findings

_LAYOUT = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1a2332"),
    hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#dee2e6"),
)

# Paleta azul-vermelho para tipos de atividade (gradiente coeso)
_ACT_COLORS = [
    "#1e3a8a",  # azul escuro
    "#1d4ed8",  # azul
    "#3b82f6",  # azul médio
    "#93c5fd",  # azul claro
    "#fca5a5",  # rosa claro
    "#f87171",  # vermelho claro
    "#ef4444",  # vermelho
    "#b91c1c",  # vermelho escuro
]
_ACT_COLOR_MAP = {act: _ACT_COLORS[i % len(_ACT_COLORS)] for i, act in enumerate(TOP_ACTS)}

# ── Composição por resultado (gráfico estático) ──────────────────────────
_comp_df   = df_composition.reset_index()
_comp_long = _comp_df.melt(
    id_vars="resultado", value_vars=TOP_ACTS,
    var_name="Atividade", value_name="Porcentagem",
)
_comp_long["resultado"] = pd.Categorical(
    _comp_long["resultado"], categories=RESULT_ORDER, ordered=True
)
_comp_long = _comp_long.sort_values("resultado")

_fig_comp = go.Figure()
for act in TOP_ACTS:
    sub = _comp_long[_comp_long["Atividade"] == act]
    _fig_comp.add_trace(go.Bar(
        name=act,
        y=sub["resultado"],
        x=sub["Porcentagem"],
        orientation="h",
        marker_color=_ACT_COLOR_MAP[act],
        marker_line_width=0,
        text=[f"{v:.0f}%" if v >= 5 else "" for v in sub["Porcentagem"]],
        textposition="inside",
        insidetextanchor="middle",
        textfont=dict(size=8, color="white"),
        hovertemplate=f"<b>{act}</b><br>%{{y}}: %{{x:.1f}}%<extra></extra>",
    ))
_fig_comp.update_layout(
    **_LAYOUT,
    barmode="stack",
    height=300,
    margin=dict(t=10, b=10, l=10, r=10),
    xaxis=dict(range=[0, 101], ticksuffix="%",
               showgrid=False, showline=True, linecolor="#dee2e6"),
    yaxis=dict(showgrid=False, showline=False, tickfont_size=11),
    legend=dict(orientation="h", y=-0.30, font_size=9, itemwidth=60),
)


def _make_streamgraph(resultado: str, week_range: list) -> go.Figure:
    sub = df_weekly[
        (df_weekly["resultado"] == resultado) &
        (df_weekly["week"] >= week_range[0]) &
        (df_weekly["week"] <= week_range[1]) &
        (df_weekly["activity_type"].isin(TOP_ACTS))
    ].copy()
    if sub.empty:
        return go.Figure()

    fig = go.Figure()
    for act in TOP_ACTS:
        d = sub[sub["activity_type"] == act].sort_values("week")
        if d.empty:
            continue
        fig.add_trace(go.Scatter(
            x=d["week"], y=d["mean_clicks"],
            name=act,
            mode="lines",
            stackgroup="one",
            fillcolor=_ACT_COLOR_MAP.get(act, "#999"),
            line=dict(width=0.5, color=_ACT_COLOR_MAP.get(act, "#999")),
            hovertemplate=f"<b>{act}</b><br>Semana %{{x}}<br>%{{y:.2f}} cliques/est.<extra></extra>",
        ))
    fig.update_layout(
        **_LAYOUT,
        height=370,
        xaxis=dict(title="Semana do módulo",
                   showgrid=False, showline=True, linecolor="#dee2e6"),
        yaxis=dict(title="Cliques médios / estudante",
                   showgrid=True, gridcolor="#f0f4f8"),
        legend=dict(orientation="h", y=-0.22, font_size=9, itemwidth=60),
    )
    return fig


def _make_heatmap(resultado: str, week_range: list) -> go.Figure:
    sub = df_weekly[
        (df_weekly["resultado"] == resultado) &
        (df_weekly["week"] >= week_range[0]) &
        (df_weekly["week"] <= week_range[1]) &
        (df_weekly["activity_type"].isin(TOP_ACTS))
    ].copy()
    if sub.empty:
        return go.Figure()

    piv = sub.pivot_table(
        index="activity_type", columns="week",
        values="mean_clicks", fill_value=0,
    ).reindex(index=TOP_ACTS, fill_value=0)

    fig = go.Figure(go.Heatmap(
        z=piv.values,
        x=list(piv.columns),
        y=list(piv.index),
        colorscale="Blues",
        showscale=True,
        colorbar=dict(thickness=10, len=0.8, tickfont_size=9,
                      title=dict(text="cliques/est.", font_size=9)),
        hovertemplate="Semana %{x} — %{y}<br>%{z:.2f} cliques/est.<extra></extra>",
    ))
    fig.update_layout(
        **_LAYOUT,
        height=300,
        margin=dict(t=10, b=10, l=10, r=60),
        xaxis=dict(title="Semana", showgrid=False, tickfont_size=10),
        yaxis=dict(showgrid=False, tickfont_size=10),
    )
    return fig


layout = html.Div([
    html.Div([
        html.H2("Q6 — Tipos de Atividade AVA que Distinguem o Sucesso", className="page-title"),
        html.P(
            "Distinction usa 1,3× mais forumng e 1,6× mais oucontent que Withdrawn. "
            "A separação entre grupos é visível desde a semana 1–4.",
            className="page-subtitle",
        ),
    ], className="page-header"),

    dbc.Card(dbc.CardBody(dbc.Row([
        dbc.Col([
            html.Label("Grupo de resultado", style={"fontSize": "0.78rem", "fontWeight": "600"}),
            dcc.Dropdown(
                id="p6-filter-result",
                options=[{"label": r, "value": r} for r in RESULT_ORDER],
                value="Distinction",
                clearable=False,
                style={"fontSize": "0.83rem"},
            ),
        ], width=4),
        dbc.Col([
            html.Label("Intervalo de semanas", style={"fontSize": "0.78rem", "fontWeight": "600"}),
            dcc.RangeSlider(
                id="p6-week-range", min=0, max=30, step=1,
                value=[0, 30],
                marks={i: str(i) for i in range(0, 31, 5)},
                tooltip={"placement": "bottom"},
            ),
        ], width=8),
    ])), className="filter-bar mb-3"),

    dbc.Row([
        dbc.Col(kpi_card("Distinction: forumng",  "23,7%",  "#1d4ed8", "💬", "vs 21,7% Withdrawn", "positive"), width=3),
        dbc.Col(kpi_card("Distinction: oucontent", "28,0%", "#1e3a8a", "📖", "vs 24,0% Withdrawn", "positive"), width=3),
        dbc.Col(kpi_card("Withdrawn: homepage",    "19,1%", "#dc2626", "🏠", "vs 17,6% Distinction", "negative"), width=3),
        dbc.Col(kpi_card("Separação visível",       "Sem 1–4","#b45309","📅", "engajamento diverge cedo"), width=3),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Distinction mostra uso mais sustentado de oucontent e forumng", className="chart-title"),
                    html.P("Streamgraph: cliques médios/semana empilhados por tipo de atividade", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p6-streamgraph", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=12,
        ),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("O pico de uso varia por semana conforme o tipo de atividade", className="chart-title"),
                    html.P("Heatmap: intensidade de cliques por atividade e semana", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p6-heatmap-weekly", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Distinction e Withdrawn têm composições de cliques distintas", className="chart-title"),
                    html.P("% de cliques por tipo de atividade para cada resultado (todos os módulos)", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(figure=_fig_comp, config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
    ], className="g-3 mb-3"),

    html.Div([
        "Estudantes com ",
        html.B("Distinction"),
        " usam mais forumng (23,7%) e oucontent (28%). Os ",
        html.B("evadidos"),
        " navegam homepage (19,1%) e subpage (10,7%) sem consumir conteúdo real. "
        "A separação entre grupos é nítida desde a ",
        html.B("semana 1–4"),
        ".",
    ], className="insight-box"),
])


@callback(
    Output("p6-streamgraph",    "figure"),
    Output("p6-heatmap-weekly", "figure"),
    Input("p6-filter-result",   "value"),
    Input("p6-week-range",      "value"),
)
def update_p6(resultado, week_range):
    if not resultado:
        resultado = "Distinction"
    if not week_range:
        week_range = [0, 30]
    return _make_streamgraph(resultado, week_range), _make_heatmap(resultado, week_range)
