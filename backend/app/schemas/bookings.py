from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from .common import MAX_CAPACITY


class TicketRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    tickets: Annotated[int, Field(strict=True, ge=1, le=MAX_CAPACITY)]
