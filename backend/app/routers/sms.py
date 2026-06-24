from fastapi import APIRouter, HTTPException

from app.services.phone_link_sms import sms_sync_status, sync_phone_link_sms

router = APIRouter(prefix="/api/sms", tags=["sms"])


@router.get("/status")
def status():
    try:
        return sms_sync_status()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.post("/sync")
def sync():
    try:
        return sync_phone_link_sms()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"短信同步失败: {exc}")
