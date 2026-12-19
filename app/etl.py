import csv
from io import StringIO
from datetime import datetime
from pathlib import Path

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import BASE_DIR
from app.models.etl_run import EtlRun
from app.models.markets import Markets
from pydantic import ValidationError
from app.schemas import MarketsIn


UPLOAD_DIR = BASE_DIR / "app" / "data" / "uploads"
SAMPLE_CSV = BASE_DIR / "app" / "data" / "sample" / "markets.csv"


def parse_csv(payload: bytes):
    try:
        text = payload.decode("utf-8-sig")
        reader = csv.DictReader(StringIO(text, newline=""), strict=True)
        if reader.fieldnames != ["name", "adress", "operating_mode"]:
            raise ValueError("Первая строка файла должна быть name, adress, operating_mode")
        markets = []
        for row in reader:
            if None in row:
                raise ValueError("Строка содержит лишние поля")
            try:
                markets.append(MarketsIn(**row))
            except ValidationError:
                raise ValueError("Проверьте поле")
        if not markets:
            raise ValueError("Файл не подходит")
        return markets
    except csv.Error:
        raise ValueError("Проверьте разделители")
    except UnicodeError:
        raise ValueError("Требуется кодировка UTF-8")

def create_run(db: Session, mode: str, path: str, user_id: int):
    run = EtlRun(source_filename=path, started_by_id=user_id, mode=mode)
    db.add(run)
    db.commit()
    return run

def fail_run(db: Session, run: EtlRun, error: Exception):
    db.rollback()
    run.error = str(error)
    run.status = "failed"
    run.finished_at = datetime.now()
    db.commit()

def finish_run(
        db: Session,
        run: EtlRun,
        extracted: int,
        rejected: int
):
    run.finished_at = datetime.now()
    run.status = "finished"
    run.rows_extracted = extracted
    run.rows_rejected = rejected
    db.commit()

def run_etl(db: Session, path: Path, user_id: int):
    run = create_run(db, "etl", path.name, user_id)
    try:
        rows = parse_csv(path.read_bytes())
        db.add_all([Markets(**row.model_dump()) for row in rows])
        finish_run(db, run, len(rows), 0)
    except IntegrityError:
        fail_run(db, run, ValueError("Адрес повторяется"))
    except ValueError as error:
        fail_run(db, run, error)
    except OSError:
        fail_run(db, run, ValueError("Не удалось прочитать"))
    return run

def list_sources():
    files = sorted((p.name for p in UPLOAD_DIR.glob("*.csv") if p.is_file()), reverse=True)
    return files + ["sample"]

def resolve_source(name: str):
    if name == "sample":
        return SAMPLE_CSV
    if name in list_sources():
        return UPLOAD_DIR / name
    return None
