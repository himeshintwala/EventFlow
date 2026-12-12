from datetime import datetime, timedelta, timezone
from conftest import event_data, create_event


def test_events_are_protected_and_admin_writes_only(client, user):
    assert client.get('/api/events').status_code == 401
    assert client.get('/api/events', headers={'Authorization': 'Bearer broken'}).status_code == 401
    assert client.post('/api/events', headers=user, json=event_data()).status_code == 403
    for path, method in [('/api/events/1','put'),('/api/events/1','delete'),('/api/events/1/add-seats','post')]:
        assert client.request(method, path, headers=user, json={'seats': 2}).status_code == 403


def test_unique_code_on_create_and_update(client, admin):
    first = create_event(client, admin)
    second = create_event(client, admin, code='EV-002')
    assert client.post('/api/events', headers=admin, json=event_data(code=' ev-001 ')).status_code == 409
    assert client.put(f"/api/events/{second['id']}", headers=admin, json={'code':first['code']}).status_code == 409


def test_search_upcoming_and_combined_filters(client, admin, user):
    wanted = create_event(client, admin)
    create_event(client, admin, code='EV-002', category='concert')
    create_event(client, admin, code='PAST', startsAt=(datetime.now(timezone.utc)-timedelta(days=1)).isoformat())
    assert len(client.get('/api/events', headers=user).json()) == 2
    response = client.get('/api/events/search', headers=user, params={'name':'summit','venue':'ahmed','category':'conference','minPrice':100,'maxPrice':200})
    assert [event['id'] for event in response.json()] == [wanted['id']]
    assert client.get('/api/events/search', headers=user, params={'minPrice':200,'maxPrice':100}).status_code == 422


def test_update_add_seats_and_delete(client, admin, user):
    event = create_event(client, admin)
    path = f"/api/events/{event['id']}"
    assert client.put(path, headers=admin, json={'name':'Updated'}).json()['name'] == 'Updated'
    assert client.post(path+'/add-seats', headers=admin, json={'seats':5}).json()['seatsAvailable'] == 15
    assert client.post(path+'/add-seats', headers=admin, json={'seats':-1}).status_code == 422
    assert client.delete(path, headers=admin).status_code == 204
    assert client.get('/api/events', headers=user).json() == []


def test_invalid_event_values(client, admin):
    for changes in [{'ticketPrice':-1},{'ticketPrice':1.001},{'seatsAvailable':1.5},{'startsAt':'2026-12-30T10:00:00'},{'name':' '}]:
        assert client.post('/api/events', headers=admin, json=event_data(**changes)).status_code == 422
