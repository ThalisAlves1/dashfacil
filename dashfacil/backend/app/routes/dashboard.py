import json
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.file_reader import read_spreadsheet
from app.services.column_detector import analyze_columns, suggest_dashboard_type
from app.services.quality_checker import calculate_quality_score
from app.services.dashboard_generator import generate_dashboard

router = APIRouter()


def apply_manual_mapping(columns_analysis: list[dict], columns_mapping: str | None) -> list[dict]:
    if not columns_mapping:
        return columns_analysis

    try:
        mapping_list = json.loads(columns_mapping)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Mapeamento de colunas inválido."
        )

    mapping_by_name = {
        item.get("name"): item.get("suggested_role")
        for item in mapping_list
        if item.get("name") and item.get("suggested_role")
    }

    updated_columns = []

    for column in columns_analysis:
        column_copy = column.copy()
        column_name = column_copy.get("name")

        if column_name in mapping_by_name:
            column_copy["suggested_role"] = mapping_by_name[column_name]

        updated_columns.append(column_copy)

    return updated_columns


@router.post("/dashboard/generate")
async def generate_dashboard_from_file(
    file: UploadFile = File(...),
    columns_mapping: str | None = Form(default=None)
):
    df = await read_spreadsheet(file)

    columns_analysis = analyze_columns(df)
    columns_analysis = apply_manual_mapping(columns_analysis, columns_mapping)

    dashboard_type = suggest_dashboard_type(columns_analysis)
    quality = calculate_quality_score(df, columns_analysis)

    dashboard = generate_dashboard(
        df=df,
        columns_analysis=columns_analysis,
        dashboard_type=dashboard_type
    )

    return {
        "filename": file.filename,
        "rows": len(df),
        "columns_count": len(df.columns),
        "suggested_dashboard": dashboard_type,
        "quality": quality,
        "columns_analysis": columns_analysis,
        "dashboard": dashboard
    }