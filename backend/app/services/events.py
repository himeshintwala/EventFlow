from fastapi import HTTPException

from ..db import connection
from ..utils.dates import now, utc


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
    """Build a parameterized search with inclusive UTC and price bounds."""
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
