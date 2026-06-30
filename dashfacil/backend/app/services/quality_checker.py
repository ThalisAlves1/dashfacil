import pandas as pd


def calculate_quality_score(df: pd.DataFrame, columns_analysis: list[dict]) -> dict:
    score = 100
    warnings = []

    rows_count = len(df)
    columns_count = len(df.columns)

    if rows_count < 2:
        score -= 40
        warnings.append("A planilha possui poucas linhas de dados.")

    if columns_count < 2:
        score -= 30
        warnings.append("A planilha possui poucas colunas.")

    unnamed_columns = [
        column for column in df.columns
        if str(column).strip() == "" or str(column).lower().startswith("unnamed")
    ]

    if unnamed_columns:
        score -= 15
        warnings.append("Existem colunas sem nome ou com nome inválido.")

    total_cells = df.shape[0] * df.shape[1]
    empty_cells = int(df.isna().sum().sum())
    empty_ratio = empty_cells / total_cells if total_cells > 0 else 0

    if empty_ratio > 0.30:
        score -= 25
        warnings.append("A planilha possui muitos campos vazios.")
    elif empty_ratio > 0.10:
        score -= 10
        warnings.append("A planilha possui alguns campos vazios.")

    has_number = any(column["detected_type"] == "number" for column in columns_analysis)
    has_date = any(column["detected_type"] == "date" for column in columns_analysis)

    if not has_number:
        score -= 30
        warnings.append("Não encontramos coluna numérica para criar indicadores.")

    if not has_date:
        score -= 10
        warnings.append("Não encontramos coluna de data. O dashboard será gerado sem análise por período.")

    score = max(0, min(100, score))

    if score >= 90:
        status = "Excelente"
    elif score >= 70:
        status = "Boa"
    elif score >= 50:
        status = "Precisa de ajustes"
    else:
        status = "Não recomendada"

    return {
        "score": score,
        "status": status,
        "warnings": warnings
    }
