"""Provision an administrator and optional synthetic future events locally."""
import argparse
import getpass
import os
from datetime import datetime, timedelta, timezone

from .auth import add_user
from .schemas.auth import Registration
from .db import initialize, connection
from .utils.dates import utc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--email', default='admin@example.com')
    parser.add_argument('--demo', action='store_true', help='Insert synthetic events')
    args = parser.parse_args()
    email = args.email.strip().lower()
    path = os.getenv('EVENTFLOW_DB', 'data/eventflow.sqlite3')
    initialize(path)
    with connection(path) as db:
        existing = db.execute('SELECT role FROM users WHERE email=?', (email,)).fetchone()
    if existing is None:
        data = Registration(name='EventFlow Admin', email=email, password=getpass.getpass('Choose admin password (8+ characters): '))
        add_user(path, data.name, data.email, data.password, 'ADMIN')
        print('Administrator created.')
    elif existing['role'] != 'ADMIN':
        raise SystemExit('Email already belongs to a non-admin user. Use another email.')
    else:
        print('Administrator already exists.')
    if args.demo:
        rows = [('EF-MUSIC','Soundscape Live','Riverfront Arena, Ahmedabad','concert',79900,80),
                ('EF-TECH','DevConnect Summit','GIFT City, Gandhinagar','conference',49900,120),
                ('EF-SPORT','Friday Football League','City Sports Ground, Ahmedabad','sports',29900,24),
                ('EF-STAGE','Stories After Dark','Studio Theatre, Ahmedabad','theatre',39900,40),
                ('EF-JAZZ','Midnight Jazz Sessions','The Courtyard, Ahmedabad','concert',69900,0),
                ('EF-DESIGN','Design Forward','Creative Hub, Ahmedabad','conference',59900,50)]
        with connection(path, write=True) as db:
            for index,(code,name,venue,category,price,seats) in enumerate(rows):
                start = utc(datetime.now(timezone.utc) + timedelta(days=3+index*3))
                db.execute('INSERT OR IGNORE INTO events(code,name,venue,category,starts_at,price_paise,seats_available) VALUES(?,?,?,?,?,?,?)', (code,name,venue,category,start,price,seats))
        print('Sample events ready.')


if __name__ == '__main__':
    main()
