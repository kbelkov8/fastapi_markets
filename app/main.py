from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.database import BASE_DIR, DB_PATH, Base, engine
from app.seed import init_db
from app.routs import api, auth, etl
from app.templates import templates


init_db()


app = FastAPI()


app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
for routes in (auth, api, etl):
    app.include_router(routes.router)


@app.exception_handler(401)
def login_required(request: Request):
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie("session_id")
    return response


@app.exception_handler(403)
def forbidden(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="403.html",
        status_code=403
    )
