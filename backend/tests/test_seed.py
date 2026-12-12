from app.auth import add_user
from app.db import connection
from app.seed import main
from conftest import login


def test_seed_creates_admin_and_is_repeatable(client, monkeypatch):
    path = client.app.state.database_path
    monkeypatch.setenv('EVENTFLOW_DB', path)
    monkeypatch.setattr('sys.argv', ['seed', '--email', ' Admin@example.com ', '--demo'])
    monkeypatch.setattr('getpass.getpass', lambda _: 'test-admin-password')
    main()
    main()
    headers = login(client, 'admin@example.com', 'test-admin-password')
    assert len(client.get('/api/events', headers=headers).json()) == 6
    with connection(path) as db:
        assert db.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 1


def test_seed_cannot_promote_an_existing_user(client, monkeypatch):
    import pytest
    path = client.app.state.database_path
    add_user(path, 'Customer', 'customer@example.com', 'test-password')
    monkeypatch.setenv('EVENTFLOW_DB', path)
    monkeypatch.setattr('sys.argv', ['seed', '--email', 'customer@example.com'])
    with pytest.raises(SystemExit, match='non-admin'):
        main()
    with connection(path) as db:
        assert db.execute('SELECT role FROM users').fetchone()[0] == 'USER'
