from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from .auth import current_user
from .db import connection
from .events import MAX_CAPACITY, ResourceId, get_event, now

router = APIRouter(prefix='/api', tags=['Bookings'])


class TicketRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    tickets: Annotated[int, Field(strict=True, ge=1, le=MAX_CAPACITY)]


BOOKING_QUERY = '''SELECT b.*, e.name AS event_name, e.venue, e.starts_at, e.code
 FROM bookings b JOIN events e ON e.id=b.event_id'''


def booking_json(row):
    return {'id':row['id'], 'userId':row['user_id'], 'eventId':row['event_id'],
            'eventName':row['event_name'], 'eventCode':row['code'], 'venue':row['venue'],
            'startsAt':row['starts_at'], 'tickets':row['tickets'],
            'ticketPrice':row['price_paise']/100, 'totalPrice':row['total_paise']/100,
            'bookedAt':row['booked_at'], 'status':row['status']}


def get_booking(db, booking_id):
    booking = db.execute(BOOKING_QUERY+' WHERE b.id=?', (booking_id,)).fetchone()
    if booking is None:
        raise HTTPException(404, 'Booking not found')
    return booking


@router.post('/events/{event_id}/book', status_code=201)
def book(event_id: ResourceId, data: TicketRequest, request: Request, user=Depends(current_user)):
    # All reads and writes take place in one serialized SQLite write transaction.
    with connection(request.app.state.database_path, write=True) as db:
        event = get_event(db, event_id)
        booked_at = now()
        if event['starts_at'] <= booked_at:
            raise HTTPException(409, 'This event has already started')
        if data.tickets > event['seats_available']:
            raise HTTPException(409, 'Not enough seats available')
        db.execute('UPDATE events SET seats_available=seats_available-? WHERE id=?', (data.tickets,event_id))
        cursor = db.execute('''INSERT INTO bookings(user_id,event_id,tickets,price_paise,total_paise,booked_at,status)
            VALUES(?,?,?,?,?,?,'confirmed')''', (user['id'],event_id,data.tickets,event['price_paise'],
                                                 event['price_paise']*data.tickets,booked_at))
        return booking_json(get_booking(db,cursor.lastrowid))


@router.get('/bookings/me')
def my_bookings(request: Request, user=Depends(current_user)):
    with connection(request.app.state.database_path) as db:
        return [booking_json(row) for row in db.execute(BOOKING_QUERY+' WHERE b.user_id=? ORDER BY b.booked_at DESC', (user['id'],))]


@router.post('/bookings/{booking_id}/cancel')
def cancel(booking_id: ResourceId, request: Request, user=Depends(current_user)):
    with connection(request.app.state.database_path, write=True) as db:
        booking = get_booking(db,booking_id)
        if booking['user_id'] != user['id']:
            raise HTTPException(403, 'Only the booking owner can cancel')
        if booking['status'] != 'confirmed':
            raise HTTPException(409, 'Booking already cancelled')
        if booking['starts_at'] <= now():
            raise HTTPException(409, 'Event has already started')
        db.execute("UPDATE bookings SET status='cancelled' WHERE id=?",(booking_id,))
        db.execute('UPDATE events SET seats_available=seats_available+? WHERE id=?', (booking['tickets'],booking['event_id']))
        return booking_json(get_booking(db,booking_id))
