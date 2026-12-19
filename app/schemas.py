from pydantic import BaseModel, ConfigDict, Field


class MarketsIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=2, max_length=60)
    adress: str = Field(min_length=8, max_length=200)
    operating_mode: str = Field(pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]-([01][0-9]|2[0-3]):[0-5][0-9]$")
