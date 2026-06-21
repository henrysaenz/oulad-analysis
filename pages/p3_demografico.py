"""Página 3 — Q3: Perfil do Estudante."""
import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, dcc, html

dash.register_page(__name__, path="/demografico", name="Q3 — Perfil do Estudante", order=3)

from components.filters import filter_bar
from components.kpi_card import kpi_card
from data_loader import COLORS, RESULT_ORDER, df_master, findings

_LAYOUT = dict(
    paper_bgcolor="white", plot_bgcolor="white",
    font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1a2332"),
    hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#dee2e6"),
)

_AGE_ORDER = ["0-35", "35-55", "55<="]
_EDU_ORDER = [
    "No Formal quals",
    "Lower Than A Level",
    "A Level or Equivalent",
    "HE Qualification",
    "Post Graduate Qualification",
]

layout = html.Div([
    html.Div([
        html.H2("Q3 — Perfil do Estudante", className="page-title"),
        html.P(
            "A escolaridade prévia é o preditor demográfico mais forte (Qui² p ≈ 10⁻²¹²). "
            "Estudantes com deficiência têm 1,49× mais risco de evasão.",
            className="page-subtitle",
        ),
    ], className="page-header"),
    filter_bar("p3"),

    dbc.Row([
        dbc.Col(kpi_card("Preditor mais forte", "Escolaridade prévia",
                         "#1d4ed8", "📚", "Qui² p ≈ 10⁻²¹²"), width=3),
        dbc.Col(kpi_card("OR Deficiência", "1,49×",
                         "#dc2626", "♿", "mais risco de evasão", "negative"), width=3),
        dbc.Col(kpi_card("Evasão c/ defic.", "39,3%",
                         "#dc2626", "⚠️", "vs 30,3% sem deficiência", "negative"), width=3),
        dbc.Col(kpi_card("p-valor gênero", "0,00088",
                         "#64748b", "👥", "significativo · efeito pequeno"), width=3),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Estudantes mais velhos têm menor evasão", className="chart-title"),
                    html.P("Resultado por faixa etária (Qui² p = 2,8×10⁻⁴⁵)", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p3-age", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("♀ Mulheres superam levemente os homens na aprovação", className="chart-title"),
                    html.P("Distribuição de resultados por gênero (Qui² p = 8,8×10⁻⁴)", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p3-gender", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Maior nível de escolaridade → menor evasão e maior distinção", className="chart-title"),
                    html.P("Resultado por nível de escolaridade — preditor mais forte (Qui² p ≈ 10⁻²¹²)", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p3-edu", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=12,
        ),
    ], className="g-3 mb-3"),

    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Deficiência eleva a evasão em 9 pontos percentuais", className="chart-title"),
                    html.P("Resultado por deficiência declarada (OR = 1,49)", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p3-disability", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Todas as variáveis demográficas mostram associação significativa", className="chart-title"),
                    html.P("Heatmap: % de Withdrawn por categoria e variável", className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(dcc.Graph(id="p3-heatmap", config={"displayModeBar": False}), type="circle", color="#1d4ed8"),
            ], className="chart-card"),
            width=6,
        ),
    ], className="g-3 mb-3"),

    html.Div([
        "A ",
        html.B("escolaridade prévia"),
        " é o preditor demográfico mais potente (Qui² p ≈ 10⁻²¹²). "
        "Estudantes com deficiência têm ",
        html.B("1,49×"),
        " mais risco de evasão (39,3% vs 30,3%). "
        "O gênero é significativo, mas o efeito é pequeno. "
        "Todas as variáveis mostram associação com o resultado (p < 0,05).",
    ], className="insight-box"),
])


def _stacked100(df_in, col, order=None):
    ct = pd.crosstab(df_in[col], df_in["resultado"]).reindex(columns=RESULT_ORDER, fill_value=0)
    if order:
        ct = ct.reindex([o for o in order if o in ct.index])
    ct_pct = ct.div(ct.sum(axis=1), axis=0) * 100
    fig = go.Figure()
    for res in RESULT_ORDER:
        if res not in ct_pct.columns:
            continue
        vals = ct_pct[res]
        fig.add_trace(go.Bar(
            name=res,
            y=ct_pct.index,
            x=vals,
            orientation="h",
            marker_color=COLORS[res],
            marker_line_width=0,
            text=[f"{v:.0f}%" if v >= 7 else "" for v in vals],
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(size=9, color="white"),
            hovertemplate=f"<b>%{{y}} — {res}</b><br>%{{x:.1f}}%<extra></extra>",
        ))
    fig.add_vline(x=50, line_dash="dot", line_color="#cbd5e1", line_width=1)
    fig.update_layout(
        **_LAYOUT,
        barmode="stack",
        xaxis=dict(range=[0, 100], ticksuffix="%",
                   showgrid=False, showline=True, linecolor="#dee2e6", tickfont_size=11),
        yaxis=dict(showgrid=False, showline=False, tickfont_size=11),
        legend=dict(orientation="h", y=-0.22, font_size=10),
        showlegend=True,
    )
    return fig


def _gender_chart(df_in):
    """Gráfico espelhado F vs M com silhuetas ♀/♂ e segmentos de resultado."""
    ct = (
        pd.crosstab(df_in["gender"], df_in["resultado"])
        .reindex(columns=RESULT_ORDER, fill_value=0)
    )
    pct = ct.div(ct.sum(axis=1), axis=0) * 100
    n_f = int(ct.loc["F"].sum()) if "F" in ct.index else 0
    n_m = int(ct.loc["M"].sum()) if "M" in ct.index else 0

    fig = go.Figure()

    # Barras empilhadas 100% — verticais — para ♀ e ♂
    for res in RESULT_ORDER:
        v_f = float(pct.loc["F", res]) if "F" in pct.index else 0
        v_m = float(pct.loc["M", res]) if "M" in pct.index else 0
        fig.add_trace(go.Bar(
            name=res,
            x=["♀", "♂"],
            y=[v_f, v_m],
            marker_color=COLORS[res],
            marker_line_width=0,
            text=[f"{v:.0f}%" if v >= 6 else "" for v in [v_f, v_m]],
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(size=11, color="white", family="Inter, sans-serif"),
            hovertemplate=f"<b>%{{x}} — {res}</b><br>%{{y:.1f}}%<extra></extra>",
        ))

    # Anotações de silhueta acima de cada barra
    fig.add_annotation(x="♀", y=106, text="<b>♀</b>", showarrow=False,
                       font=dict(size=36, color="#1d4ed8"), yref="y",
                       xanchor="center", yanchor="bottom")
    fig.add_annotation(x="♂", y=106, text="<b>♂</b>", showarrow=False,
                       font=dict(size=36, color="#dc2626"), yref="y",
                       xanchor="center", yanchor="bottom")
    # N abaixo de cada barra
    fig.add_annotation(x="♀", y=-8, text=f"n = {n_f:,}", showarrow=False,
                       font=dict(size=10, color="#64748b"), yref="y",
                       xanchor="center", yanchor="top")
    fig.add_annotation(x="♂", y=-8, text=f"n = {n_m:,}", showarrow=False,
                       font=dict(size=10, color="#64748b"), yref="y",
                       xanchor="center", yanchor="top")

    fig.update_layout(
        **_LAYOUT,
        barmode="stack",
        height=280,
        margin=dict(t=55, b=35, l=10, r=10),
        xaxis=dict(showgrid=False, showline=False,
                   tickfont=dict(size=20, color="#1a2332")),
        yaxis=dict(range=[0, 100], ticksuffix="%",
                   showgrid=True, gridcolor="#f0f4f8",
                   showline=False, tickfont_size=10),
        showlegend=True,
        legend=dict(orientation="h", y=-0.18, font_size=10),
    )
    return fig


@callback(
    Output("p3-age",        "figure"),
    Output("p3-gender",     "figure"),
    Output("p3-edu",        "figure"),
    Output("p3-disability", "figure"),
    Output("p3-heatmap",    "figure"),
    Input("p3-filter-module",        "value"),
    Input("p3-filter-presentation",  "value"),
)
def update_p3(modules, presentations):
    dff = df_master.copy()
    if modules:       dff = dff[dff["code_module"].isin(modules)]
    if presentations: dff = dff[dff["code_presentation"].isin(presentations)]

    dff["age_str"] = dff["age_band"].astype(str)
    dff["edu_str"] = dff["highest_education"].astype(str)

    fig_age    = _stacked100(dff, "age_str", _AGE_ORDER)
    fig_age.update_layout(height=230, legend=dict(y=-0.28))

    fig_gender = _gender_chart(dff)

    fig_edu    = _stacked100(dff, "edu_str", _EDU_ORDER)
    fig_edu.update_layout(height=270, legend=dict(y=-0.18))

    fig_dis    = _stacked100(dff, "disability")
    fig_dis.update_layout(height=200, showlegend=False)

    # ── Heatmap: % por categoria e resultado ──────────────────────────────
    rows = {}
    for col, lbl, order in [
        ("age_str",   "Faixa etária",  _AGE_ORDER),
        ("gender",    "Gênero",        None),
        ("edu_str",   "Escolaridade",  _EDU_ORDER),
        ("disability","Deficiência",   None),
    ]:
        ct = pd.crosstab(dff[col], dff["resultado"]).reindex(columns=RESULT_ORDER, fill_value=0)
        pct = ct.div(ct.sum(axis=1), axis=0) * 100
        cats = order if order else list(pct.index)
        for cat in cats:
            if cat in pct.index:
                rows[f"{lbl}: {cat}"] = pct.loc[cat]

    hm_df = pd.DataFrame(rows).T.reindex(columns=RESULT_ORDER, fill_value=0)

    fig_hm = go.Figure(go.Heatmap(
        z=hm_df.values,
        x=list(hm_df.columns),
        y=list(hm_df.index),
        colorscale="RdBu",
        zmid=25,
        reversescale=True,
        showscale=True,
        colorbar=dict(thickness=10, len=0.8, tickfont_size=9,
                      title=dict(text="%", font_size=10)),
        text=hm_df.map(lambda v: f"{v:.0f}").values,
        texttemplate="%{text}%",
        textfont_size=9,
        hovertemplate="<b>%{y} — %{x}</b><br>%{z:.1f}%<extra></extra>",
    ))
    fig_hm.update_layout(
        **_LAYOUT,
        height=380,
        margin=dict(t=10, b=10, l=10, r=60),
        xaxis=dict(showgrid=False, tickfont_size=11, side="bottom"),
        yaxis=dict(showgrid=False, tickfont_size=10),
    )
    return fig_age, fig_gender, fig_edu, fig_dis, fig_hm
