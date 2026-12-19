from fastapi import APIRouter, Depends, Form, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_user, require_role
from app.models.markets import Markets
from app.models.users import Users
from app.schemas import MarketsIn
from app.templates import templates

router = APIRouter()
admin = require_role("admin")


def find_market(db, market_id):
    market = db.get(Markets, market_id)
    if market is None:
        raise HTTPException(404, "Магазин не найден")
    return market

def save(request, db, user, name, adress, operating_mode, market=None):
    values = dict(name=name, adress=adress, operating_mode=operating_mode)
    market_id = market.id if market else None
    try:
        data = MarketsIn(**values)
    except ValidationError:
        return form_page(request, user, values, market_id, "ошибка")
    if market is None:
        market = Markets()
        db.add(market)
    market.name = data.name
    market.adress = data.adress
    market.operating_mode = data.operating_mode
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return form_page(request, user, values, market_id, "Этот адрес уже есть")
    return RedirectResponse(f"/markets/{market.id}?saved=1", status_code=303)

@router.get("/markets")
def markets(
        request: Request,
        db: Session = Depends(get_db),
        user: Users = Depends(require_user)
):
    rows = db.scalars(select(Markets).order_by(Markets.name, Markets.id)).all()
    return templates.TemplateResponse(request=request, name="markets.html", context={"rows": rows, "user": user})

def form_page(request, user, values, market_id=None, error=None):
    return templates.TemplateResponse(request=request, name="market_form.html",
        context={"user": user, "market": values, "market_id": market_id, "error": error},
        status_code=400 if error else 200)

@router.get("/markets/new")
def new_market(request: Request, user: Users = Depends(admin)):
    return form_page(request, user, {})

@router.get("/markets/{market_id}")
def detail(
        request: Request,
        market_id: int,
        db: Session = Depends(get_db),
        user: Users = Depends(require_user)
):
    return templates.TemplateResponse(
        request=request,
        name="detail.html",
        context={
            "user": user,
            "market": find_market(db, market_id)
        }
    )

@router.get("/markets/{market_id}/edit")
def edit(
        request: Request,
        market_id: int,
        db: Session = Depends(get_db),
        user: Users = Depends(admin)
):
    return form_page(request, user, find_market(db, market_id), market_id)

@router.post("/markets")
def create(
        request: Request,
        name: str = Form(),
        adress: str = Form(),
        operating_mode: str = Form(),
        db: Session = Depends(get_db),
        user: Users = Depends(admin)
):
    return save(request, db, user, name, adress, operating_mode)

@router.post("/markets/{market_id}/edit")
def update(
        request: Request,
        market_id: int,
        name: str = Form(),
        adress: str = Form(),
        operating_mode: str = Form(),
        db: Session = Depends(get_db),
        user: Users = Depends(admin)
):
    return save(request, db, user, name, adress, operating_mode, find_market(db, market_id))

@router.delete("/api/markets/{market_id}", status_code=204)
def delete(market_id: int, db: Session = Depends(get_db), user: Users = Depends(admin)):
    db.delete(find_market(db, market_id))
    db.commit()
    return Response(status_code=204)
