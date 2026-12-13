from fastapi import APIRouter, Depends, Request

from .dependencies.auth import current_user
from .schemas.bookings import TicketRequest
from .schemas.common import ResourceId
from .services.bookings import cancel_booking, list_user_bookings, reserve_tickets

router = APIRouter(prefix='/api', tags=['Bookings'])


@router.post('/events/{event_id}/book', status_code=201)
def book(event_id: ResourceId, data: TicketRequest, request: Request, user=Depends(current_user)):
    return reserve_tickets(request.app.state.database_path, event_id, user['id'], data.tickets)


@router.get('/bookings/me')
def my_bookings(request: Request, user=Depends(current_user)):
    return list_user_bookings(request.app.state.database_path, user['id'])


@router.post('/bookings/{booking_id}/cancel')
def cancel(booking_id: ResourceId, request: Request, user=Depends(current_user)):
    return cancel_booking(request.app.state.database_path, booking_id, user['id'])
