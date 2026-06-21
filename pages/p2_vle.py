"""Página 2 — Q2: Engajamento no AVA (Ambiente Virtual de Aprendizagem).

Melhorias de desempenho:
- Callbacks separados: violino+barras (rápido) e dispersograma (lento, carrega depois)
- Filtro sem .copy() — usa máscara booleana diretamente
- Contorno 2D: ncontours reduzido de 12→8, amostra reduzida de 4000→2000
- OLS pré-calculado em espaço log(x) com scipy — sem statsmodels

Interatividade adicionada:
- Clicar em uma barra → destaca o grupo no violino e no dispersograma
- dcc.Store com resultado ativo para cross-filtering
- dcc.Loading em todos os gráficos (indicador visual enquanto carrega)
"""
import dash
import dash_bootstrap_components as dbc
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, State, callback, dcc, html
from scipy import stats

dash.register_page(__name__, path="/vle", name="Q2 — Engajamento AVA", order=2)

from components.filters import filter_bar
from components.kpi_card import kpi_card
from data_loader import COLORS, RESULT_ORDER, df_master, findings

_LAYOUT_BASE = dict(
    paper_bgcolor="white",
    plot_bgcolor="white",
    font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#1a2332"),
    hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#dee2e6"),
)
_XAXIS = dict(showgrid=False, zeroline=False, showline=True,
              linecolor="#dee2e6", tickfont_size=11)
_YAXIS = dict(showgrid=True, gridcolor="#f0f4f8", zeroline=False,
              showline=False, tickfont_size=11)


def _ols_trace(x_log: np.ndarray, y: np.ndarray, color: str, name: str) -> go.Scatter:
    mask = np.isfinite(x_log) & np.isfinite(y)
    if mask.sum() < 10:
        return go.Scatter(x=[], y=[], showlegend=False)
    slope, intercept, r, _, _ = stats.linregress(x_log[mask], y[mask])
    x_range = np.linspace(x_log[mask].min(), x_log[mask].max(), 200)
    return go.Scatter(
        x=np.exp(x_range),
        y=slope * x_range + intercept,
        mode="lines",
        line=dict(color=color, width=2.5),
        name=f"{name} (r={r:.2f})",
        hovertemplate=(
            f"<b>{name} — tendência OLS</b><br>"
            "Cliques: %{x:,.0f}<br>Nota estimada: %{y:.1f}<extra></extra>"
        ),
    )


layout = html.Div([
    html.Div([
        html.H2("Q2 — Mais cliques implicam melhores resultados?", className="page-title"),
        html.P(
            "Estudantes com Distinction acumulam 8,5× mais cliques do que os que evadem. "
            "Correlação de Spearman cliques ↔ nota: ρ = 0,356 (p < 0,001).",
            className="page-subtitle",
        ),
    ], className="page-header"),

    dcc.Store(id="p2-active-result", data=None),
    filter_bar("p2", with_result=True),

    dbc.Row([
        dbc.Col(kpi_card("Cliques — Distinction", "2.667", "#1d4ed8", "🖱️",
                         "mediana 1.896 · 8,5× mais que evadidos", "positive"), width=3),
        dbc.Col(kpi_card("Cliques — Withdrawn",   "314",   "#dc2626", "📉",
                         "mediana 89 · 8,5× menos que Distinction", "negative"), width=3),
        dbc.Col(kpi_card("Spearman ρ",             "0,356", "#1d4ed8", "📈",
                         "cliques ↔ nota · p < 0,001"), width=3),
        dbc.Col(kpi_card("Kruskal-Wallis",          "H = 14.857", "#dc2626", "📊",
                         "diferenças entre grupos · p < 0,001"), width=3),
    ], className="g-3 mb-3"),

    # Violino + barras (carregam rápido — callback separado)
    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Distinction supera em cliques todos os demais grupos",
                           className="chart-title"),
                    html.P("Distribuição de cliques totais por resultado (escala log)",
                           className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(
                    dcc.Graph(id="p2-violin", config={"displayModeBar": False}),
                    type="circle", color="#1d4ed8",
                ),
            ], className="chart-card"),
            width=6,
        ),
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Lacuna de engajamento: 8,5× entre Distinction e Withdrawn",
                           className="chart-title"),
                    html.P("Média de cliques ± IC 95% · Clique em uma barra para destacar no dispersograma",
                           className="chart-subtitle"),
                ], className="chart-card-header"),
                dcc.Loading(
                    dcc.Graph(id="p2-bar-media", config={"displayModeBar": False}),
                    type="circle", color="#1d4ed8",
                ),
            ], className="chart-card"),
            width=6,
        ),
    ], className="g-3 mb-3"),

    # Dispersograma (carrega depois — callback independente)
    dbc.Row([
        dbc.Col(
            html.Div([
                html.Div([
                    html.P("Mais cliques → nota mais alta — relação mais forte em Distinction",
                           className="chart-title"),
                    html.P(
                        "Densidade de 32 mil estudantes + regressão OLS por grupo "
                        "(eixo X em escala logarítmica) · Clique em uma barra para destacar um grupo",
                        className="chart-subtitle",
                    ),
                ], className="chart-card-header"),
                dcc.Loading(
                    dcc.Graph(
                        id="p2-scatter",
                        config={
                            "displayModeBar": True,
                            "modeBarButtonsToRemove": ["lasso2d", "autoScale2d"],
                            "toImageButtonOptions": {"format": "png", "width": 1200, "height": 600},
                        },
                    ),
                    type="circle", color="#1d4ed8",
                ),
            ], className="chart-card"),
            width=12,
        ),
    ], className="g-3 mb-3"),

    html.Div([
        "Os estudantes com ",
        html.B("Distinction"),
        " acumulam em média 2.667 cliques (mediana 1.896). Os que evadem (",
        html.B("Withdrawn"),
        ") apenas 314 (mediana 89). A correlação de Spearman ",
        html.B(f"ρ = {findings['p2_spearman_rho']:.3f}"),
        " confirma que o engajamento no AVA é um preditor significativo do sucesso "
        "acadêmico (p < 0,001).",
    ], className="insight-box"),
])


def _filter(modules, presentations, results):
    """Filtra df_master sem .copy() — usa máscara booleana (mais rápido)."""
    mask = pd.Series(True, index=df_master.index)
    if modules:       mask &= df_master["code_module"].isin(modules)
    if presentations: mask &= df_master["code_presentation"].isin(presentations)
    if results:       mask &= df_master["resultado"].isin(results)
    return df_master[mask]


# ── Callback 1: toggle resultado ativo ao clicar na barra ─────────────────
@callback(
    Output("p2-active-result", "data"),
    Input("p2-bar-media", "clickData"),
    State("p2-active-result", "data"),
    prevent_initial_call=True,
)
def toggle_result(click_data, current):
    if click_data is None:
        return None
    clicked = click_data["points"][0].get("y")
    return None if clicked == current else clicked


# ── Callback 2: violino + barras (rápido) ────────────────────────────────
@callback(
    Output("p2-violin",    "figure"),
    Output("p2-bar-media", "figure"),
    Input("p2-filter-module",       "value"),
    Input("p2-filter-presentation", "value"),
    Input("p2-filter-result",       "value"),
    Input("p2-active-result",       "data"),
)
def update_violin_bar(modules, presentations, results, active_result):
    dff    = _filter(modules, presentations, results)
    active = [r for r in RESULT_ORDER if r in dff["resultado"].unique()]

    # ── Violino ──────────────────────────────────────────────────────────
    fig1 = go.Figure()
    for res in active:
        sub = dff[dff["resultado"] == res]["clicks_totales"].dropna()
        op  = 0.72 if (active_result is None or res == active_result) else 0.15
        fig1.add_trace(go.Violin(
            x=np.log10(sub.clip(lower=1)),
            name=res,
            orientation="h",
            side="positive",
            box_visible=True,
            meanline_visible=True,
            line_color=COLORS[res],
            fillcolor=COLORS[res],
            opacity=op,
            points=False,
        ))
    fig1.update_layout(
        **_LAYOUT_BASE,
        height=310,
        margin=dict(t=30, b=30, l=10, r=10),
        xaxis=dict(**_XAXIS, title="log₁₀(cliques totais)",
                   tickvals=[0, 1, 2, 3, 4],
                   ticktext=["1", "10", "100", "1k", "10k"]),
        yaxis=dict(**_YAXIS, title=""),
        showlegend=False,
        violinmode="overlay",
    )

    # ── Barras de média ± IC 95% ─────────────────────────────────────────
    st = (
        dff.groupby("resultado")["clicks_totales"]
        .agg(["mean", "std", "count"])
        .reindex(active).fillna(0)
    )
    st["se"] = st["std"] / np.sqrt(st["count"])

    bar_colors  = [COLORS[r] for r in st.index]
    bar_opacities = [
        0.95 if (active_result is None or r == active_result) else 0.25
        for r in st.index
    ]
    bar_borders = [
        dict(color="#1a2332", width=2.5) if r == active_result
        else dict(color=COLORS[r], width=0)
        for r in st.index
    ]

    fig2 = go.Figure()
    for i, res in enumerate(st.index):
        fig2.add_trace(go.Bar(
            y=[res],
            x=[st.loc[res, "mean"]],
            orientation="h",
            error_x=dict(type="data",
                         array=[st.loc[res, "se"] * 1.96],
                         visible=True, color="#475569",
                         thickness=1.5, width=6),
            marker=dict(color=bar_colors[i],
                        opacity=bar_opacities[i],
                        line=bar_borders[i]),
            text=[f"{st.loc[res, 'mean']:,.0f}"],
            textposition="outside",
            name=res,
            showlegend=False,
            hovertemplate=(
                f"<b>{res}</b><br>"
                "Média: %{x:,.0f} cliques<br>"
                "IC 95%: ±%{error_x.array:,.0f}<br>"
                "<i>Clique para destacar</i><extra></extra>"
            ),
        ))
    fig2.add_vline(
        x=dff["clicks_totales"].mean(),
        line_dash="dot", line_color="#94a3b8", line_width=1.5,
        annotation_text=f"Média global: {dff['clicks_totales'].mean():,.0f}",
        annotation_position="top right", annotation_font_size=10,
    )
    fig2.update_layout(
        **_LAYOUT_BASE,
        height=310,
        margin=dict(t=30, b=30, l=10, r=80),
        barmode="overlay",
        xaxis=dict(**_XAXIS, title="Cliques médios (IC 95%)",
                   range=[0, st["mean"].max() * 1.35]),
        yaxis=dict(**_YAXIS, title="",
                   categoryorder="array",
                   categoryarray=list(reversed(active))),
    )
    return fig1, fig2


# ── Callback 3: dispersograma (carrega independentemente) ─────────────────
@callback(
    Output("p2-scatter", "figure"),
    Input("p2-filter-module",       "value"),
    Input("p2-filter-presentation", "value"),
    Input("p2-filter-result",       "value"),
    Input("p2-active-result",       "data"),
)
def update_scatter(modules, presentations, results, active_result):
    dff    = _filter(modules, presentations, results)
    active = [r for r in RESULT_ORDER if r in dff["resultado"].unique()]

    sub_sc = dff[dff["score_promedio"].notna() & (dff["clicks_totales"] > 0)]
    x_log  = np.log(sub_sc["clicks_totales"].clip(lower=1))

    fig3 = go.Figure()

    # Contorno de densidade 2D (mostra a população inteira sem overplotting)
    fig3.add_trace(go.Histogram2dContour(
        x=sub_sc["clicks_totales"],
        y=sub_sc["score_promedio"],
        colorscale="Blues",
        reversescale=False,
        showscale=False,
        contours_coloring="fill",
        line_width=0,
        opacity=0.25,
        ncontours=8,
        hoverinfo="skip",
        name="Densidade",
    ))

    # Amostra de pontos coloridos — 2.000 pontos para velocidade
    sample_n = min(2000, len(sub_sc))
    samp     = sub_sc.sample(sample_n, random_state=42)
    for res in active:
        s  = samp[samp["resultado"] == res]
        if s.empty:
            continue
        op = 0.50 if (active_result is None or res == active_result) else 0.07
        fig3.add_trace(go.Scatter(
            x=s["clicks_totales"],
            y=s["score_promedio"],
            mode="markers",
            name=res,
            marker=dict(color=COLORS[res], size=4, opacity=op, line=dict(width=0)),
            customdata=s[["code_module", "resultado"]].values,
            hovertemplate=(
                "<b>%{customdata[1]}</b><br>"
                "Módulo: %{customdata[0]}<br>"
                "Cliques: %{x:,}<br>"
                "Nota: %{y:.1f}<extra></extra>"
            ),
        ))

    # Linhas de regressão OLS por grupo
    for res in active:
        sg = sub_sc[sub_sc["resultado"] == res]
        if len(sg) < 20:
            continue
        is_active = (active_result is None or res == active_result)
        t = _ols_trace(
            np.log(sg["clicks_totales"].clip(lower=1)).values,
            sg["score_promedio"].values,
            COLORS[res], res,
        )
        t.line.width = 3.0 if res == active_result else 2.0
        t.opacity    = 1.0 if is_active else 0.18
        fig3.add_trace(t)

    r_val = findings["p2_spearman_rho"]
    fig3.add_annotation(
        xref="paper", yref="paper", x=0.98, y=0.04,
        text=f"Spearman ρ = {r_val:.3f}  (p < 0,001)",
        showarrow=False, font=dict(size=11, color="#475569"),
        bgcolor="rgba(255,255,255,0.85)", bordercolor="#e2e8f0",
        borderwidth=1, borderpad=6, align="right",
    )
    fig3.update_layout(
        **_LAYOUT_BASE,
        height=440,
        margin=dict(t=30, b=40, l=60, r=10),
        xaxis=dict(**_XAXIS, type="log",
                   title="Cliques totais (escala logarítmica)",
                   tickvals=[1, 10, 100, 500, 1000, 5000, 10000, 50000],
                   ticktext=["1", "10", "100", "500", "1k", "5k", "10k", "50k"]),
        yaxis=dict(**_YAXIS, title="Nota média (%)"),
        legend=dict(orientation="h", y=1.08, x=0, font_size=11,
                    bgcolor="rgba(255,255,255,0)", borderwidth=0),
    )
    return fig3
