from datetime import datetime
from typing import Annotated

from fastapi import HTTPException, Query

Limit = Annotated[int, Query(ge=1, le=1000)]
Offset = Annotated[int, Query(ge=0, le=1_000_000)]


def validate_period(since: datetime | None, until: datetime | None):
    if any(value is not None and value.utcoffset() is None for value in (since, until)):
        raise HTTPException(422, "Précisez le fuseau horaire des bornes.")
    if since is not None and until is not None and since >= until:
        raise HTTPException(422, "La fin doit être postérieure au début.")
