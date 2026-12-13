from fastapi import HTTPException

from ..db import connection
from ..utils.dates import now
from .events import get_event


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


def reserve_tickets(database_path, event_id, user_id, tickets):
    """Reserve inventory and snapshot the price in the same write transaction."""
    # All reads and writes take place in one serialized SQLite write transaction.
    with connection(database_path, write=True) as db:
        event = get_event(db, event_id)
        booked_at = now()
        if event['starts_at'] <= booked_at:
            raise HTTPException(409, 'This event has already started')
        if tickets > event['seats_available']:
            raise HTTPException(409, 'Not enough seats available')
        db.execute('UPDATE events SET seats_available=seats_available-? WHERE id=?', (tickets,event_id))
        cursor = db.execute('''INSERT INTO bookings(user_id,event_id,tickets,price_paise,total_paise,booked_at,status)
            VALUES(?,?,?,?,?,?,'confirmed')''', (user_id,event_id,tickets,event['price_paise'],
                                                 event['price_paise']*tickets,booked_at))
        return booking_json(get_booking(db,cursor.lastrowid))


def list_user_bookings(database_path, user_id):
    with connection(database_path) as db:
        return [booking_json(row) for row in db.execute(BOOKING_QUERY+' WHERE b.user_id=? ORDER BY b.booked_at DESC', (user_id,))]


def cancel_booking(database_path, booking_id, user_id):
    """Validate ownership and eligibility, then restore inventory exactly once."""
    with connection(database_path, write=True) as db:
        booking = get_booking(db,booking_id)
        if booking['user_id'] != user_id:
            raise HTTPException(403, 'Only the booking owner can cancel')
        if booking['status'] != 'confirmed':
            raise HTTPException(409, 'Booking already cancelled')
        if booking['starts_at'] <= now():
            raise HTTPException(409, 'Event has already started')
        db.execute("UPDATE bookings SET status='cancelled' WHERE id=?",(booking_id,))
        db.execute('UPDATE events SET seats_available=seats_available+? WHERE id=?', (booking['tickets'],booking['event_id']))
        return booking_json(get_booking(db,booking_id))
