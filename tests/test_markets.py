import pytest
from pydantic import ValidationError
from app.etl import parse_csv
from app.schemas import MarketsIn

ROW = {"name": "Магазин", "adress": "ул. Лесная, 10", "operating_mode": "08:00-22:00"}


def test_name_trimmed():
    assert MarketsIn(**(ROW | {"name": "  magazin "})).name == "magazin"

def test_invalid_hours():
    with pytest.raises(ValidationError):
        MarketsIn(**(ROW | {"operating_mode": "25:10-26:00"}))

def test_short_address():
    with pytest.raises(ValidationError):
        MarketsIn(**(ROW | {"adress": "pup"}))

def test_csv_wrong_header():
    with pytest.raises(ValueError):
        parse_csv(b"name,score\nmarket,10")

