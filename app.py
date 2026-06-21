"""
app.py — Ponto de entrada do dashboard OULAD.
Executar: python app.py  →  http://localhost:8050
"""
import dash
import dash_bootstrap_components as dbc
from dash import html

# Importar dados (carregados uma só vez aqui, antes de registrar as páginas)
import data_loader  # noqa: F401 — side-effect: popula variáveis globais

from components.sidebar import sidebar

app = dash.Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[
        dbc.themes.FLATLY,
        "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap",
    ],
    suppress_callback_exceptions=True,
    title="OULAD Dashboard — Learning Analytics",
)

app.layout = dbc.Container(
    dbc.Row(
        [
            dbc.Col(sidebar, width=2, style={"padding": "0"}),
            dbc.Col(
                dash.page_container,
                width=10,
                className="content-col",
            ),
        ],
        className="g-0",
    ),
    fluid=True,
    style={"minHeight": "100vh"},
)

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8050, threaded=True)
