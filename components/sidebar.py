"""Barra de navegação lateral do dashboard."""
from dash import html
import dash_bootstrap_components as dbc

_PAGES = [
    ("/",            "🏠", "Visão Geral"),
    ("/desempeno",   "📊", "Q1 — Desempenho"),
    ("/vle",         "🖱️", "Q2 — Engajamento AVA"),
    ("/demografico", "👥", "Q3 — Perfil do Estudante"),
    ("/evasion",     "🚪", "Q4 — Evasão"),
    ("/modulos",     "📚", "Q5 — Módulos"),
    ("/actividad",   "📅", "Q6 — Atividade AVA"),
    ("/clusters",    "🔵", "Q7 — Segmentação"),
]

sidebar = html.Div(
    [
        # Brand
        html.Div(
            [
                html.Div(
                    [
                        html.Div("🎓", className="sidebar-brand-icon"),
                        html.H5("OULAD Analytics"),
                    ],
                    className="sidebar-brand-logo",
                ),
                html.Small("Learning Analytics Explorer"),
            ],
            className="sidebar-brand",
        ),

        # Nav label
        html.Div("Páginas", className="nav-section-label"),

        # Nav links
        dbc.Nav(
            [
                dbc.NavLink(
                    [html.Span(icon, style={"fontSize": "0.9rem"}), html.Span(label)],
                    href=href,
                    active="exact",
                    className="nav-link-sidebar",
                )
                for href, icon, label in _PAGES
            ],
            vertical=True,
            pills=False,
        ),

        # Footer stats
        html.Div(
            [
                html.Div("Dataset OULAD", style={"fontWeight": "600", "color": "#64748b", "marginBottom": "6px", "fontSize": "0.71rem", "textTransform": "uppercase", "letterSpacing": "0.05em"}),
                html.Div("32.593 matrículas"),
                html.Div("~10,66M cliques AVA"),
                html.Div("7 módulos · 4 apresentações"),
            ],
            className="sidebar-footer",
        ),
    ],
    className="sidebar",
)
