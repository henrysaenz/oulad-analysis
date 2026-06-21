"""Componentes de filtros reutilizáveis para cada página."""
from dash import html, dcc
import dash_bootstrap_components as dbc
from data_loader import MODULES, PRESENTATIONS, RESULT_ORDER


def module_filter(page_id: str):
    return dcc.Dropdown(
        id=f"{page_id}-filter-module",
        options=[{"label": m, "value": m} for m in MODULES],
        multi=True,
        placeholder="Todos os módulos",
        clearable=True,
        style={"fontSize": "0.83rem"},
    )


def presentation_filter(page_id: str):
    return dcc.Dropdown(
        id=f"{page_id}-filter-presentation",
        options=[{"label": p, "value": p} for p in PRESENTATIONS],
        multi=True,
        placeholder="Todas as apresentações",
        clearable=True,
        style={"fontSize": "0.83rem"},
    )


def result_filter(page_id: str):
    return dcc.Dropdown(
        id=f"{page_id}-filter-result",
        options=[{"label": r, "value": r} for r in RESULT_ORDER],
        multi=True,
        placeholder="Todos os resultados",
        clearable=True,
        style={"fontSize": "0.83rem"},
    )


def filter_bar(page_id: str, with_result: bool = False, extra: list | None = None):
    cols = [
        dbc.Col([html.Label("Módulo", style={"fontSize": "0.78rem", "fontWeight": "600"}),
                 module_filter(page_id)], width=3),
        dbc.Col([html.Label("Apresentação", style={"fontSize": "0.78rem", "fontWeight": "600"}),
                 presentation_filter(page_id)], width=3),
    ]
    if with_result:
        cols.append(
            dbc.Col([html.Label("Resultado", style={"fontSize": "0.78rem", "fontWeight": "600"}),
                     result_filter(page_id)], width=3)
        )
    if extra:
        cols.extend(extra)
    return dbc.Card(
        dbc.CardBody(dbc.Row(cols)),
        className="filter-bar mb-3",
    )
