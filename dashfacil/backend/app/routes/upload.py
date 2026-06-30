from fastapi import APIRouter, UploadFile, File
from app.services.file_reader import read_spreadsheet
from app.services.column_detector import analyze_columns, suggest_dashboard_type
from app.services.quality_checker import calculate_quality_score

router = APIRouter()


@router.post("/upload/analyze")
async def analyze_uploaded_file(file: UploadFile = File(...)):
    df = await read_spreadsheet(file)

    columns_analysis = analyze_columns(df)
    dashboard_type = suggest_dashboard_type(columns_analysis)
    quality = calculate_quality_score(df, columns_analysis)

    preview = df.head(10).fillna("").to_dict(orient="records")

    return {
        "filename": file.filename,
        "rows": len(df),
        "columns_count": len(df.columns),
        "columns": list(map(str, df.columns)),
        "columns_analysis": columns_analysis,
        "suggested_dashboard": dashboard_type,
        "quality": quality,
        "preview": preview
    }
