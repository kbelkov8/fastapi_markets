from pathlib import Path
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Form, Request, UploadFile
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_role
from app.etl import UPLOAD_DIR, list_sources, resolve_source, run_etl
from app.models.etl_run import EtlRun
from app.models.users import Users
from app.templates import templates

router = APIRouter()
admin = require_role("admin")


@router.get("/etl")
def etl_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(admin),
    source: str = "",
    error: str = "",
    run_id: int | None = None,
):
    runs = db.scalars(select(EtlRun).order_by(EtlRun.id.desc()).limit(20)).all()
    return templates.TemplateResponse(
        request=request,
        name="etl.html",
        context={
            "runs": runs,
            "last_run_id": run_id,
            "user": user,
            "sources": list_sources(),
            "selected": source,
            "error": error,
        }
    )

@router.post("/etl/upload")
def upload_file(file: UploadFile, user: Users = Depends(admin)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        return RedirectResponse("/etl?error=notcsv", status_code=303)

    payload = file.file.read()
    filename = Path(file.filename).name
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    (UPLOAD_DIR / filename).write_bytes(payload)
    return RedirectResponse("/etl?" + urlencode({"source": filename}), status_code=303)

@router.post("/etl/run")
def etl_run(
    db: Session = Depends(get_db),
    user: Users = Depends(admin),
    source: str = Form("sample"),
):
    path = resolve_source(source)
    if path is None:
        return RedirectResponse("/etl?error=missing", status_code=303)
    run = run_etl(db, path, user.id)
    return RedirectResponse(f"/etl?run_id={run.id}", status_code=303)
