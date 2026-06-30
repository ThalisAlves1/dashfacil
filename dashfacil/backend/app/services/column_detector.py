import pandas as pd
import re


DATE_KEYWORDS = [
    "data", "dia", "mês", "mes", "ano", "emissão", "emissao",
    "vencimento", "pagamento", "cadastro", "criação", "criacao"
]

VALUE_KEYWORDS = [
    "valor", "total", "preço", "preco", "faturamento", "receita",
    "venda", "custo", "saldo", "lucro", "r$", "bruto", "liquido", "líquido"
]

QUANTITY_KEYWORDS = [
    "quantidade", "qtd", "qtde", "unidade", "unidades", "volume"
]

PRODUCT_KEYWORDS = [
    "produto", "item", "serviço", "servico", "mercadoria", "sku"
]

SELLER_KEYWORDS = [
    "vendedor", "responsável", "responsavel", "atendente", "consultor",
    "colaborador", "funcionário", "funcionario"
]

CUSTOMER_KEYWORDS = [
    "cliente", "comprador", "empresa", "nome", "lead"
]

LOCATION_KEYWORDS = [
    "cidade", "estado", "uf", "bairro", "região", "regiao", "local"
]

STATUS_KEYWORDS = [
    "status", "situação", "situacao", "etapa", "fase"
]

PAYMENT_KEYWORDS = [
    "pagamento", "forma de pagamento", "cartão", "cartao", "pix",
    "dinheiro", "boleto"
]


def normalize_text(text: str) -> str:
    return str(text).strip().lower()


def has_keyword(column_name: str, keywords: list[str]) -> bool:
    name = normalize_text(column_name)
    return any(keyword in name for keyword in keywords)


def detect_column_type(series: pd.Series, column_name: str) -> str:
    name = normalize_text(column_name)
    clean_series = series.dropna()

    if clean_series.empty:
        return "empty"

    if has_keyword(name, DATE_KEYWORDS):
        return "date"

    if has_keyword(name, VALUE_KEYWORDS):
        return "number"

    if has_keyword(name, QUANTITY_KEYWORDS):
        return "number"

    try:
        converted_dates = pd.to_datetime(clean_series, errors="coerce", dayfirst=True)
        date_ratio = converted_dates.notna().mean()

        if date_ratio >= 0.70:
            return "date"
    except Exception:
        pass

    try:
        numeric_series = (
            clean_series.astype(str)
            .str.replace("R$", "", regex=False)
            .str.replace(".", "", regex=False)
            .str.replace(",", ".", regex=False)
            .str.replace("%", "", regex=False)
            .str.strip()
        )

        converted_numbers = pd.to_numeric(numeric_series, errors="coerce")
        number_ratio = converted_numbers.notna().mean()

        if number_ratio >= 0.70:
            return "number"
    except Exception:
        pass

    unique_ratio = clean_series.nunique() / max(len(clean_series), 1)

    if unique_ratio < 0.50:
        return "category"

    return "text"


def detect_column_role(column_name: str, detected_type: str) -> str:
    name = normalize_text(column_name)

    if detected_type == "date":
        return "period"

    if has_keyword(name, VALUE_KEYWORDS):
        return "revenue"

    if has_keyword(name, QUANTITY_KEYWORDS):
        return "quantity"

    if has_keyword(name, PRODUCT_KEYWORDS):
        return "product"

    if has_keyword(name, SELLER_KEYWORDS):
        return "seller"

    if has_keyword(name, CUSTOMER_KEYWORDS):
        return "customer"

    if has_keyword(name, LOCATION_KEYWORDS):
        return "location"

    if has_keyword(name, STATUS_KEYWORDS):
        return "status"

    if has_keyword(name, PAYMENT_KEYWORDS):
        return "payment_method"

    if detected_type == "number":
        return "metric"

    if detected_type == "category":
        return "category"

    return "text"


def analyze_columns(df: pd.DataFrame) -> list[dict]:
    result = []

    for column in df.columns:
        detected_type = detect_column_type(df[column], column)
        suggested_role = detect_column_role(column, detected_type)

        result.append({
            "name": str(column),
            "detected_type": detected_type,
            "suggested_role": suggested_role,
            "empty_values": int(df[column].isna().sum()),
            "unique_values": int(df[column].nunique())
        })

    return result


def suggest_dashboard_type(columns_analysis: list[dict]) -> str:
    roles = [column["suggested_role"] for column in columns_analysis]

    has_date = "period" in roles
    has_revenue = "revenue" in roles or "metric" in roles
    has_product = "product" in roles
    has_seller = "seller" in roles
    has_customer = "customer" in roles

    if has_date and has_revenue and (has_product or has_seller or has_customer):
        return "vendas"

    if has_date and has_revenue:
        return "financeiro"

    if has_product and "quantity" in roles:
        return "estoque"

    return "personalizado"
