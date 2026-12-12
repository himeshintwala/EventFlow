import sqlite3
from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, Query, Path
from pydantic import BaseModel, ConfigDict, Field, field_validator

from .auth import admin_user, current_user
from .db import connection

router = APIRouter(prefix='/api/events', tags=['Events'])
Text = Annotated[str, Field(min_length=1, max_length=160)]
Money = Annotated[Decimal, Field(ge=0, le=10000000, decimal_places=2, allow_inf_nan=False)]
MAX_CAPACITY = 1_000_000
Seats = Annotated[int, Field(strict=True, ge=0, le=MAX_CAPACITY)]
ResourceId = Annotated[int, Path(ge=1, le=2**63 - 1)]


def utc(value):
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError('Provide date and time with a timezone')
    return value.astimezone(timezone.utc).isoformat(timespec='microseconds')


def now():
    return utc(datetime.now(timezone.utc))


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


def event_json(row):
    return {'id': row['id'], 'code': row['code'], 'name': row['name'], 'venue': row['venue'],
            'category': row['category'], 'startsAt': row['starts_at'],
            'ticketPrice': row['price_paise']/100, 'seatsAvailable': row['seats_available']}


def get_event(db, event_id):
    event = db.execute('SELECT * FROM events WHERE id=? AND archived=0', (event_id,)).fetchone()
    if event is None:
        raise HTTPException(404, 'Event not found')
    return event


def query_events(path, include_past=False, name=None, venue=None, category=None, date_from=None,
                 date_to=None, min_price=None, max_price=None):
    clauses, values = ['archived=0'], []
    if not include_past:
        clauses.append('starts_at > ?')
        values.append(now())
    for field, value in [('name', name), ('venue', venue), ('category', category)]:
        if value:
            clauses.append(f'instr(lower({field}), lower(?)) > 0')
            values.append(value.strip())
    try:
        if date_from and date_to and utc(date_from) > utc(date_to):
            raise ValueError('Invalid date range')
        if min_price is not None and max_price is not None and min_price > max_price:
            raise ValueError('Invalid price range')
        for field, op, value in [('starts_at','>=',utc(date_from) if date_from else None),
                                 ('starts_at','<=',utc(date_to) if date_to else None),
                                 ('price_paise','>=',int(min_price*100) if min_price is not None else None),
                                 ('price_paise','<=',int(max_price*100) if max_price is not None else None)]:
            if value is not None:
                clauses.append(f'{field} {op} ?')
                values.append(value)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    with connection(path) as db:
        rows = db.execute('SELECT * FROM events WHERE ' + ' AND '.join(clauses) + ' ORDER BY starts_at, id', values).fetchall()
        return [event_json(row) for row in rows]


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
