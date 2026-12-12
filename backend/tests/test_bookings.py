from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pytest
from conftest import create_event, register, login


def book(client, event, headers, tickets=1):
    return client.post(f"/api/events/{event['id']}/book", headers=headers, json={'tickets':tickets})


def available(client, user):
    return client.get('/api/events', headers=user).json()[0]['seatsAvailable']


def test_booking_persists_price_snapshot(client, admin, user):
    event = create_event(client, admin)
    result = book(client, event, user, 2)
    assert result.status_code == 201, result.text
    booking = result.json()
    assert booking['tickets'] == 2 and booking['totalPrice'] == 399 and booking['status'] == 'confirmed'
    assert booking['bookedAt'] and booking['userId'] and booking['eventId'] == event['id']
    assert available(client, user) == 8
    client.put(f"/api/events/{event['id']}", headers=admin, json={'ticketPrice':299})
    assert client.get('/api/bookings/me', headers=user).json()[0]['totalPrice'] == 399


@pytest.mark.parametrize('tickets', [0,-1,1.5,True,'2',None,11])
def test_invalid_ticket_count_never_changes_inventory(client, admin, user, tickets):
    event = create_event(client, admin)
    assert book(client, event, user, tickets).status_code in (409,422)
    assert available(client, user) == 10
    assert client.get('/api/bookings/me', headers=user).json() == []


def test_past_event_cannot_be_booked(client, admin, user):
    event = create_event(client, admin, startsAt=(datetime.now(timezone.utc)-timedelta(days=1)).isoformat())
    assert book(client, event, user).status_code == 409


def test_cancel_owner_only_once_and_restore_seats(client, admin, user):
    event = create_event(client, admin)
    booking = book(client, event, user, 4).json()
    path = f"/api/bookings/{booking['id']}/cancel"
    register(client, 'other@example.com')
    other = login(client, 'other@example.com')
    assert client.post(path, headers=other).status_code == 403
    assert client.get('/api/bookings/me', headers=other).json() == []
    assert available(client, user) == 6
    assert client.post(path, headers=user).json()['status'] == 'cancelled'
    assert available(client, user) == 10
    assert client.post(path, headers=user).status_code == 409
    assert available(client, user) == 10


def test_cannot_cancel_after_start_or_delete_confirmed_event(client, admin, user):
    event = create_event(client, admin)
    booking = book(client, event, user).json()
    assert client.delete(f"/api/events/{event['id']}", headers=admin).status_code == 409
    client.put(f"/api/events/{event['id']}", headers=admin, json={'startsAt':(datetime.now(timezone.utc)-timedelta(days=1)).isoformat()})
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=user).status_code == 409



def test_simultaneous_bookings_cannot_oversell(client, admin, user):
    event = create_event(client, admin, seatsAvailable=1)
    register(client, 'other@example.com')
    other = login(client, 'other@example.com')

    users = [user, other]
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda headers: book(client, event, headers), users))

    assert sorted(response.status_code for response in responses) == [201, 409]
    assert available(client, user) == 0

    for headers, response in zip(users, responses):
        history = client.get('/api/bookings/me', headers=headers)
        assert history.status_code == 200
        bookings = history.json()

        if response.status_code == 201:
            assert len(bookings) == 1
            booking = bookings[0]
            assert booking['id'] == response.json()['id']
            assert booking['eventId'] == event['id']
            assert booking['tickets'] == 1
            assert booking['status'] == 'confirmed'
        else:
            assert bookings == []



def test_concurrent_cancellations_restore_inventory_once(client, admin, user):
    event = create_event(client, admin)
    booking = book(client,event,user,2).json()
    path = f"/api/bookings/{booking['id']}/cancel"
    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(lambda _: client.post(path, headers=user).status_code, range(2)))
    assert sorted(statuses) == [200,409]
    assert available(client,user) == 10


def test_booking_authentication_and_missing_resources(client, admin, user):
    assert client.get('/api/bookings/me').status_code == 401
    assert client.post('/api/events/999/book',headers=user,json={'tickets':1}).status_code == 404
    assert client.post('/api/bookings/999/cancel',headers=user).status_code == 404
