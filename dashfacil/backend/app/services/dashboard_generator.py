import pandas as pd
import numpy as np


def find_column_by_role(columns_analysis: list[dict], roles: list[str]) -> str | None:
    for role in roles:
        for column in columns_analysis:
            if column.get("suggested_role") == role:
                return column.get("name")
    return None


def clean_number_series(series: pd.Series) -> pd.Series:
    def clean_value(value):
        if pd.isna(value):
            return np.nan

        value_str = str(value).strip()

        value_str = (
            value_str
            .replace("R$", "")
            .replace("%", "")
            .replace(" ", "")
        )

        # Formato brasileiro: 1.500,50
        if "," in value_str:
            value_str = value_str.replace(".", "")
            value_str = value_str.replace(",", ".")
        else:
            value_str = value_str.replace(",", "")

        return pd.to_numeric(value_str, errors="coerce")

    return series.apply(clean_value)


def format_brl(value: float) -> str:
    try:
        formatted = f"{float(value):,.2f}"
        formatted = formatted.replace(",", "X").replace(".", ",").replace("X", ".")
        return f"R$ {formatted}"
    except Exception:
        return "R$ 0,00"


def safe_float(value) -> float:
    if pd.isna(value):
        return 0.0
    return float(value)


def generate_cards(df: pd.DataFrame, value_column: str | None) -> list[dict]:
    if not value_column or value_column not in df.columns:
        return [
            {
                "id": "total_registros",
                "title": "Total de Registros",
                "value": str(len(df)),
                "type": "number"
            }
        ]

    values = clean_number_series(df[value_column]).dropna()

    if values.empty:
        return [
            {
                "id": "total_registros",
                "title": "Total de Registros",
                "value": str(len(df)),
                "type": "number"
            }
        ]

    total_revenue = safe_float(values.sum())
    sales_count = int(values.count())
    average_ticket = safe_float(values.mean())
    max_sale = safe_float(values.max())

    return [
        {
            "id": "faturamento_total",
            "title": "Faturamento Total",
            "value": format_brl(total_revenue),
            "raw_value": total_revenue,
            "type": "currency"
        },
        {
            "id": "quantidade_vendas",
            "title": "Quantidade de Vendas",
            "value": str(sales_count),
            "raw_value": sales_count,
            "type": "number"
        },
        {
            "id": "ticket_medio",
            "title": "Ticket Médio",
            "value": format_brl(average_ticket),
            "raw_value": average_ticket,
            "type": "currency"
        },
        {
            "id": "maior_venda",
            "title": "Maior Venda",
            "value": format_brl(max_sale),
            "raw_value": max_sale,
            "type": "currency"
        }
    ]


def generate_revenue_by_period(df: pd.DataFrame, date_column: str | None, value_column: str | None) -> dict | None:
    if not date_column or not value_column:
        return None

    if date_column not in df.columns or value_column not in df.columns:
        return None

    temp_df = df[[date_column, value_column]].copy()
    temp_df[date_column] = pd.to_datetime(temp_df[date_column], errors="coerce", dayfirst=True)
    temp_df[value_column] = clean_number_series(temp_df[value_column])

    temp_df = temp_df.dropna(subset=[date_column, value_column])

    if temp_df.empty:
        return None

    temp_df["periodo"] = temp_df[date_column].dt.to_period("M").astype(str)

    grouped = (
        temp_df
        .groupby("periodo")[value_column]
        .sum()
        .reset_index()
        .sort_values("periodo")
    )

    data = [
        {
            "label": str(row["periodo"]),
            "value": safe_float(row[value_column])
        }
        for _, row in grouped.iterrows()
    ]

    return {
        "id": "vendas_por_periodo",
        "title": "Vendas por Período",
        "type": "line",
        "x_key": "label",
        "y_key": "value",
        "data": data
    }


def generate_ranking_chart(
    df: pd.DataFrame,
    category_column: str | None,
    value_column: str | None,
    chart_id: str,
    title: str,
    chart_type: str = "bar",
    limit: int = 10
) -> dict | None:
    if not category_column or not value_column:
        return None

    if category_column not in df.columns or value_column not in df.columns:
        return None

    temp_df = df[[category_column, value_column]].copy()
    temp_df[category_column] = temp_df[category_column].fillna("Não informado").astype(str)
    temp_df[value_column] = clean_number_series(temp_df[value_column])

    temp_df = temp_df.dropna(subset=[value_column])

    if temp_df.empty:
        return None

    grouped = (
        temp_df
        .groupby(category_column)[value_column]
        .sum()
        .reset_index()
        .sort_values(value_column, ascending=False)
        .head(limit)
    )

    data = [
        {
            "label": str(row[category_column]),
            "value": safe_float(row[value_column])
        }
        for _, row in grouped.iterrows()
    ]

    return {
        "id": chart_id,
        "title": title,
        "type": chart_type,
        "x_key": "label",
        "y_key": "value",
        "data": data
    }


def generate_summary_table(df: pd.DataFrame, max_rows: int = 20) -> dict:
    preview_df = df.head(max_rows).fillna("")

    return {
        "id": "tabela_resumo",
        "title": "Prévia dos Dados",
        "type": "table",
        "columns": list(map(str, preview_df.columns)),
        "data": preview_df.to_dict(orient="records")
    }


def generate_dashboard(df: pd.DataFrame, columns_analysis: list[dict], dashboard_type: str = "vendas") -> dict:
    date_column = find_column_by_role(columns_analysis, ["period"])
    value_column = find_column_by_role(columns_analysis, ["revenue", "metric"])
    product_column = find_column_by_role(columns_analysis, ["product"])
    seller_column = find_column_by_role(columns_analysis, ["seller"])
    location_column = find_column_by_role(columns_analysis, ["location"])
    payment_column = find_column_by_role(columns_analysis, ["payment_method"])

    cards = generate_cards(df, value_column)

    charts = []

    revenue_by_period = generate_revenue_by_period(df, date_column, value_column)
    if revenue_by_period:
        charts.append(revenue_by_period)

    product_chart = generate_ranking_chart(
        df=df,
        category_column=product_column,
        value_column=value_column,
        chart_id="vendas_por_produto",
        title="Vendas por Produto",
        chart_type="bar"
    )
    if product_chart:
        charts.append(product_chart)

    seller_chart = generate_ranking_chart(
        df=df,
        category_column=seller_column,
        value_column=value_column,
        chart_id="ranking_vendedores",
        title="Ranking de Vendedores",
        chart_type="bar"
    )
    if seller_chart:
        charts.append(seller_chart)

    location_chart = generate_ranking_chart(
        df=df,
        category_column=location_column,
        value_column=value_column,
        chart_id="vendas_por_localizacao",
        title="Vendas por Localização",
        chart_type="bar"
    )
    if location_chart:
        charts.append(location_chart)

    payment_chart = generate_ranking_chart(
        df=df,
        category_column=payment_column,
        value_column=value_column,
        chart_id="formas_pagamento",
        title="Vendas por Forma de Pagamento",
        chart_type="pie"
    )
    if payment_chart:
        charts.append(payment_chart)

    table = generate_summary_table(df)

    filters = []

    if date_column:
        filters.append({
            "id": "periodo",
            "label": "Período",
            "column": date_column,
            "type": "date_range"
        })

    if product_column:
        filters.append({
            "id": "produto",
            "label": "Produto",
            "column": product_column,
            "type": "select"
        })

    if seller_column:
        filters.append({
            "id": "vendedor",
            "label": "Vendedor",
            "column": seller_column,
            "type": "select"
        })

    if location_column:
        filters.append({
            "id": "localizacao",
            "label": "Localização",
            "column": location_column,
            "type": "select"
        })

    return {
        "title": "Dashboard de Vendas" if dashboard_type == "vendas" else "Dashboard Personalizado",
        "dashboard_type": dashboard_type,
        "detected_columns": {
            "date_column": date_column,
            "value_column": value_column,
            "product_column": product_column,
            "seller_column": seller_column,
            "location_column": location_column,
            "payment_column": payment_column
        },
        "cards": cards,
        "charts": charts,
        "filters": filters,
        "tables": [table]
    }