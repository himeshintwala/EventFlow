from typing import Annotated

from fastapi import Path

MAX_CAPACITY = 1_000_000
ResourceId = Annotated[int, Path(ge=1, le=2**63 - 1)]
