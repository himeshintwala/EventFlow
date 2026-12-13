import { test } from 'node:test';
import assert from 'node:assert/strict';
import { initialFilters, buildSearchPath } from '../src/utils/search.js';
import { hasStarted, toLocalDateInput } from '../src/utils/format.js';

test('empty filters request the unfiltered events endpoint', () => {
    assert.equal(buildSearchPath(initialFilters), '/events');
});

test('search combines encoded values and preserves a zero price', () => {
    const path = buildSearchPath({ ...initialFilters, name: 'Rock & Roll', venue: 'Ahmedabad', minPrice: '0' });
    const url = new URL(path, 'http://example.test');
    assert.equal(url.pathname, '/events/search');
    assert.deepEqual(Object.fromEntries(url.searchParams), { name: 'Rock & Roll', venue: 'Ahmedabad', minPrice: '0' });
});

test('calendar search includes the full local start and end dates', () => {
    const path = buildSearchPath({ ...initialFilters, dateFrom: '2030-06-01', dateTo: '2030-06-02' });
    const params = new URL(path, 'http://example.test').searchParams;
    assert.equal(params.get('dateFrom'), new Date(2030, 5, 1).toISOString());
    assert.equal(params.get('dateTo'), new Date(2030, 5, 2, 23, 59, 59, 999).toISOString());
});

test('event editor retains the local time when displaying a UTC timestamp', () => {
    assert.equal(toLocalDateInput(new Date(2030, 5, 1, 14, 30).toISOString()), '2030-06-01T14:30');
});

test('event availability distinguishes past and future timestamps', () => {
    assert.equal(hasStarted('2000-01-01T00:00:00Z'), true);
    assert.equal(hasStarted('2999-01-01T00:00:00Z'), false);
});
