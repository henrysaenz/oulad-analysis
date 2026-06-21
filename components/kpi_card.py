"""Componente KPI card mejorado con indicador de tendencia."""
from dash import html
import dash_bootstrap_components as dbc


def kpi_card(
    title: str,
    value: str,
    color: str = "#2563eb",
    icon: str = "📊",
    subtitle: str = "",
    delta_type: str = "",          # "positive" | "negative" | ""
):
    """
    Tarjeta KPI con borde de color superior, icono y subtítulo opcional.
    delta_type colorea el subtítulo: 'positive' = verde, 'negative' = rojo.
    """
    delta_class = f"kpi-delta {delta_type}".strip()

    return dbc.Card(
        dbc.CardBody([
            html.Div(
                html.Span(icon, style={"fontSize": "1.1rem"}),
                className="kpi-icon",
                style={"background": f"{color}18"},
            ),
            html.Div(value, className="kpi-value", style={"color": color}),
            html.Div(title, className="kpi-label"),
            html.Div(subtitle, className=delta_class) if subtitle else None,
        ]),
        className="kpi-card",
        style={"--kpi-color": color},
    )
