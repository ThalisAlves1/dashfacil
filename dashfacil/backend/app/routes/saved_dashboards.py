from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Any
from app.services.supabase_client import get_supabase

router = APIRouter()


class SaveDashboardPayload(BaseModel):
    title: str = Field(default="Dashboard sem título")
    dashboard_type: str = Field(default="vendas")
    file_name: str | None = None
    rows_count: int = 0
    columns_count: int = 0
    quality_score: int = 0
    quality_status: str | None = None
    columns_analysis: list[dict[str, Any]] = Field(default_factory=list)
    dashboard_json: dict[str, Any]
    hidden_cards: list[str] = Field(default_factory=list)
    hidden_charts: list[str] = Field(default_factory=list)


@router.post("/dashboards/save")
def save_dashboard(payload: SaveDashboardPayload):
    supabase = get_supabase()

    data = {
        "title": payload.title,
        "dashboard_type": payload.dashboard_type,
        "file_name": payload.file_name,
        "rows_count": payload.rows_count,
        "columns_count": payload.columns_count,
        "quality_score": payload.quality_score,
        "quality_status": payload.quality_status,
        "columns_analysis": payload.columns_analysis,
        "dashboard_json": payload.dashboard_json,
        "hidden_cards": payload.hidden_cards,
        "hidden_charts": payload.hidden_charts,
    }

    try:
        response = (
            supabase
            .table("dashboards")
            .insert(data)
            .execute()
        )

        return {
            "message": "Dashboard salvo com sucesso.",
            "dashboard": response.data[0] if response.data else None
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao salvar dashboard: {str(error)}"
        )


@router.get("/dashboards")
def list_dashboards():
    supabase = get_supabase()

    try:
        response = (
            supabase
            .table("dashboards")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        return {
            "dashboards": response.data
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao listar dashboards: {str(error)}"
        )


@router.get("/dashboards/{dashboard_id}")
def get_dashboard(dashboard_id: str):
    supabase = get_supabase()

    try:
        response = (
            supabase
            .table("dashboards")
            .select("*")
            .eq("id", dashboard_id)
            .single()
            .execute()
        )

        return {
            "dashboard": response.data
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao buscar dashboard: {str(error)}"
        )


@router.delete("/dashboards/{dashboard_id}")
def delete_dashboard(dashboard_id: str):
    supabase = get_supabase()

    try:
        supabase.table("dashboards").delete().eq("id", dashboard_id).execute()

        return {
            "message": "Dashboard excluído com sucesso."
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao excluir dashboard: {str(error)}"
        )
