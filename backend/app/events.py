import sqlite3
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, Query

from .db import connection
from .dependencies.auth import admin_user, current_user
from .schemas.common import MAX_CAPACITY, ResourceId
from .schemas.events import AddSeats, EventCreate, EventUpdate
from .services.events import event_json, get_event, query_events
from .utils.dates import utc

router = APIRouter(prefix='/api/events', tags=['Events'])


@router.get('')
def list_events(request: Request, includePast: bool = False, user=Depends(current_user)):
    if includePast and user['role'] != 'ADMIN':
        raise HTTPException(403, 'Administrator access required')
    return query_events(request.app.state.database_path, includePast)


@router.get('/search')
def search(request: Request, name: str | None = None, venue: str | None = None,
           category: str | None = None, dateFrom: datetime | None = None, dateTo: datetime | None = None,
           minPrice: Annotated[Decimal | None, Query(ge=0, le=10000000, decimal_places=2)] = None,
           maxPrice: Annotated[Decimal | None, Query(ge=0, le=10000000, decimal_places=2)] = None,
           user=Depends(current_user)):
    return query_events(request.app.state.database_path, name=name, venue=venue, category=category,
                        date_from=dateFrom, date_to=dateTo, min_price=minPrice, max_price=maxPrice)


@router.post('', status_code=201)
def create(data: EventCreate, request: Request, user=Depends(admin_user)):
    try:
        with connection(request.app.state.database_path, write=True) as db:
            cursor = db.execute('INSERT INTO events(code,name,venue,category,starts_at,price_paise,seats_available) VALUES(?,?,?,?,?,?,?)',
                                (data.code, data.name, data.venue, data.category, utc(data.startsAt), int(data.ticketPrice*100), data.seatsAvailable))
            return event_json(get_event(db, cursor.lastrowid))
    except sqlite3.IntegrityError as exc:
        raise HTTPException(409, 'Event code already exists') from exc


@router.put('/{event_id}')
def update(event_id: ResourceId, data: EventUpdate, request: Request, user=Depends(admin_user)):
    changes = data.model_dump(exclude_unset=True)
    if not changes or any(value is None for value in changes.values()):
        raise HTTPException(422, 'Provide non-null event fields to update')
    mapping = {'code':'code','name':'name','venue':'venue','category':'category','startsAt':'starts_at','ticketPrice':'price_paise'}
    if 'startsAt' in changes:
        changes['startsAt'] = utc(changes['startsAt'])
    if 'ticketPrice' in changes:
        changes['ticketPrice'] = int(changes['ticketPrice']*100)
    try:
        with connection(request.app.state.database_path, write=True) as db:
            get_event(db, event_id)
            db.execute('UPDATE events SET ' + ', '.join(mapping[key]+'=?' for key in changes) + ' WHERE id=?',
                       (*changes.values(), event_id))
            return event_json(get_event(db, event_id))
    except sqlite3.IntegrityError as exc:
        raise HTTPException(409, 'Event code already exists') from exc


@router.delete('/{event_id}', status_code=204)
def delete(event_id: ResourceId, request: Request, user=Depends(admin_user)):
    with connection(request.app.state.database_path, write=True) as db:
        get_event(db, event_id)
        if db.execute("SELECT 1 FROM bookings WHERE event_id=? AND status='confirmed'", (event_id,)).fetchone():
            raise HTTPException(409, 'Cannot delete an event with confirmed bookings')
        db.execute('UPDATE events SET archived=1 WHERE id=?', (event_id,))
    return Response(status_code=204)


@router.post('/{event_id}/add-seats')
def add_seats(event_id: ResourceId, data: AddSeats, request: Request, user=Depends(admin_user)):
    """Cap total inventory, including tickets already reserved by customers."""
    with connection(request.app.state.database_path, write=True) as db:
        event = get_event(db, event_id)
        confirmed_tickets = db.execute(
            "SELECT COALESCE(SUM(tickets), 0) FROM bookings "
            "WHERE event_id=? AND status='confirmed'", (event_id,)
        ).fetchone()[0]
        if event['seats_available'] + confirmed_tickets + data.seats > MAX_CAPACITY:
            raise HTTPException(422, 'Seat capacity limit exceeded')
        db.execute('UPDATE events SET seats_available=seats_available+? WHERE id=?', (data.seats,event_id))
        return event_json(get_event(db,event_id))
