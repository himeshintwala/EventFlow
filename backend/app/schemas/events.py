from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .common import MAX_CAPACITY
from ..utils.dates import utc

Text = Annotated[str, Field(min_length=1, max_length=160)]
Money = Annotated[Decimal, Field(ge=0, le=10000000, decimal_places=2, allow_inf_nan=False)]
Seats = Annotated[int, Field(strict=True, ge=0, le=MAX_CAPACITY)]


class EventUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    code: Text | None = None
    name: Text | None = None
    venue: Text | None = None
    category: Text | None = None
    startsAt: datetime | None = None
    ticketPrice: Money | None = None

    @field_validator('startsAt')
    @classmethod
    def timezone_required(cls, value):
        if value is not None:
            utc(value)
        return value

    @field_validator('code')
    @classmethod
    def normalized_code(cls, value):
        return value.upper() if value else value


class EventCreate(EventUpdate):
    code: Text
    name: Text
    venue: Text
    category: Text
    startsAt: datetime
    ticketPrice: Money
    seatsAvailable: Seats


class AddSeats(BaseModel):
    model_config = ConfigDict(extra='forbid')
    seats: Annotated[int, Field(strict=True, ge=1, le=MAX_CAPACITY)]
