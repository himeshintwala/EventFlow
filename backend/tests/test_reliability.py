from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from app.db import connection
from app.main import create_app
from conftest import create_event, login, register


def test_date_range_filter(client, admin, user):
    current = datetime.now(timezone.utc)
    early = create_event(client, admin, startsAt=(current+timedelta(days=2)).isoformat())
    create_event(client, admin, code='LATER', startsAt=(current+timedelta(days=10)).isoformat())
    params = {'dateFrom':(current+timedelta(days=1)).isoformat(),'dateTo':(current+timedelta(days=3)).isoformat()}
    assert [item['id'] for item in client.get('/api/events/search',headers=user,params=params).json()] == [early['id']]
    assert client.get('/api/events/search',headers=user,params={'dateFrom':params['dateTo'],'dateTo':params['dateFrom']}).status_code == 422


def test_database_survives_application_restart(tmp_path):
    path = str(tmp_path/'persistent.sqlite3')
    secret = 'test-key-for-persistence-at-least-32-characters'
    with TestClient(create_app(path, secret)) as first:
        assert register(first).status_code == 201
    with TestClient(create_app(path, secret)) as second:
        assert login(second)['Authorization'].startswith('Bearer ')


def test_transaction_rolls_back_when_booking_insert_fails(client, admin, user):
    import sqlite3
    event = create_event(client, admin)
    with connection(client.app.state.database_path,write=True) as db:
        db.execute("CREATE TRIGGER reject_booking BEFORE INSERT ON bookings BEGIN SELECT RAISE(ABORT,'simulated insert error'); END;")
    with pytest.raises(sqlite3.IntegrityError):
        client.post(f"/api/events/{event['id']}/book",headers=user,json={'tickets':2})
    assert client.get('/api/events',headers=user).json()[0]['seatsAvailable'] == 10
    assert client.get('/api/bookings/me',headers=user).json() == []


def test_validation_does_not_echo_secret_input(client):
    result = register(client,password='secret!')
    assert result.status_code == 422
    assert 'secret!' not in result.text


def test_capacity_includes_confirmed_tickets(client, admin, user):
    event = create_event(client, admin, seatsAvailable=1_000_000)
    path = f"/api/events/{event['id']}"
    booking = client.post(path+'/book', headers=user, json={'tickets': 1}).json()
    assert client.post(path+'/add-seats', headers=admin, json={'seats': 1}).status_code == 422
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=user).status_code == 200
    assert client.get('/api/events', headers=user).json()[0]['seatsAvailable'] == 1_000_000


def test_out_of_range_resource_ids_are_rejected(client, admin, user):
    huge_id = 2**63
    for method, path, headers, body in [
        ('PUT', f'/api/events/{huge_id}', admin, {'name': 'Updated'}),
        ('DELETE', f'/api/events/{huge_id}', admin, None),
        ('POST', f'/api/events/{huge_id}/add-seats', admin, {'seats': 1}),
        ('POST', f'/api/events/{huge_id}/book', user, {'tickets': 1}),
        ('POST', f'/api/bookings/{huge_id}/cancel', user, None),
    ]:
        response = client.request(method, path, headers=headers, json=body)
        assert response.status_code == 422
