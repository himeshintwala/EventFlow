import { test } from 'node:test';
import assert from 'node:assert/strict';
import { request, json } from '../src/api.js';

test('sends the bearer token and JSON request body', async (t) => {
    t.mock.method(globalThis, 'fetch', async (path, options) => {
        assert.equal(path, '/api/events/1/book');
        assert.equal(options.headers.Authorization, 'Bearer test-token');
        assert.equal(options.body, '{"tickets":2}');
        return new Response('{"id":1}', { status: 201 });
    });
    assert.deepEqual(await request('/events/1/book', 'test-token', json('POST', { tickets: 2 })), { id: 1 });
});

test('preserves the server error message and status', async (t) => {
    t.mock.method(globalThis, 'fetch', async () => new Response('{"detail":"Not enough seats available"}', { status: 409 }));
    await assert.rejects(request('/events/1/book'), { message: 'Not enough seats available', status: 409 });
});

test('handles empty successful delete responses', async (t) => {
    t.mock.method(globalThis, 'fetch', async () => new Response(null, { status: 204 }));
    assert.equal(await request('/events/1', 'token', json('DELETE')), null);
});

test('shows a useful error when the API returns a non-JSON gateway failure', async (t) => {
    t.mock.method(globalThis, 'fetch', async () => new Response('Bad Gateway', { status: 502 }));
    await assert.rejects(request('/events'), { message: 'The server could not complete your request. Please try again.', status: 502 });
});

test('shows a useful error when the network is unavailable', async (t) => {
    t.mock.method(globalThis, 'fetch', async () => { throw new TypeError('Failed to fetch'); });
    await assert.rejects(request('/events'), { message: 'Unable to connect. Check your connection and try again.' });
});
