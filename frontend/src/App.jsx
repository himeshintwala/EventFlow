import React from 'react';
import { request, json } from './api.js';
import AuthPage from './pages/AuthPage.jsx';
import ExplorePage from './pages/ExplorePage.jsx';
import BookingsPage from './pages/BookingsPage.jsx';
import AdminPage from './pages/AdminPage.jsx';
import SiteHeader from './components/SiteHeader.jsx';
import Notice from './components/Notice.jsx';
import { initialFilters, buildSearchPath } from './utils/search.js';
import { readSession } from './utils/session.js';

export default class App extends React.Component {
    state = {
        session: readSession(), register: false, page: 'explore',
        events: [], bookings: [], filters: { ...initialFilters },
        selected: null, editor: null, busy: false, error: '', message: '',
    };

    componentDidMount() {
        if (this.state.session) this.load('explore');
        // Re-evaluate time-based availability even without user input.
        this.timer = setInterval(() => this.forceUpdate(), 30000);
    }

    componentWillUnmount() {
        clearInterval(this.timer);
    }

    logout = () => {
        sessionStorage.removeItem('eventflow-session');
        this.setState({
            session: null, register: false, page: 'explore', events: [], bookings: [],
            selected: null, editor: null, filters: { ...initialFilters },
            busy: false, error: '', message: '',
        });
    };

    /** Centralize request feedback and sign out when the server rejects an expired session. */
    run = async (action) => {
        this.setState({ busy: true, error: '', message: '' });
        try {
            await action();
        } catch (error) {
            if (error.status === 401 && this.state.session) {
                this.logout();
                this.setState({ error: 'Your session expired. Please sign in again.' });
            } else {
                this.setState({ error: error.message });
            }
        } finally {
            this.setState({ busy: false });
        }
    };

    api = (path, options) => request(path, this.state.session?.token, options);

    authenticate = data => this.run(async () => {
        if (this.state.register) {
            await request('/auth/register', null, json('POST', data));
            this.setState({ register: false, message: 'Account created. Sign in with your new credentials.' });
            return;
        }
        const session = await request('/auth/login', null, json('POST', data));
        sessionStorage.setItem('eventflow-session', JSON.stringify(session));
        this.setState({ session, page: 'explore' });
        const events = await request('/events', session.token);
        this.setState({ events });
    });

    refresh = async (page, filters = this.state.filters) => {
        if (page === 'bookings') {
            this.setState({ bookings: await this.api('/bookings/me') });
        } else {
            const path = page === 'admin' ? '/events?includePast=true' : buildSearchPath(filters);
            this.setState({ events: await this.api(path) });
        }
    };

    load = page => {
        this.setState({ page, selected: null, editor: null, events: [], bookings: [] });
        return this.run(() => this.refresh(page));
    };

    /** Refresh from the server after a successful write; never guess the remaining inventory. */
    mutate = (path, method, data, message, confirmText) => {
        if (confirmText && !window.confirm(confirmText)) return;
        return this.run(async () => {
            await this.api(path, json(method, data));
            await this.refresh(this.state.page);
            this.setState({ selected: null, editor: null, message });
        });
    };

    changeFilter = event => {
        const { name, value } = event.target;
        this.setState({ filters: { ...this.state.filters, [name]: value } });
    };

    resetFilters = () => {
        this.setState({ filters: { ...initialFilters } });
        this.run(() => this.refresh('explore', initialFilters));
    };

    bookTickets = (id, tickets) => this.mutate(
        `/events/${id}/book`, 'POST', { tickets }, 'Booking confirmed! View your tickets in My bookings.',
    );

    cancelBooking = id => this.mutate(
        `/bookings/${id}/cancel`, 'POST', undefined, 'Booking cancelled. Seats have been returned.', 'Cancel this booking?',
    );

    saveEvent = (id, data) => this.mutate(
        id ? `/events/${id}` : '/events', id ? 'PUT' : 'POST', data, id ? 'Event updated.' : 'Event created.',
    );

    removeEvent = id => this.mutate(`/events/${id}`, 'DELETE', undefined, 'Event deleted.', 'Delete this event?');
    addSeats = (id, seats) => this.mutate(`/events/${id}/add-seats`, 'POST', { seats }, 'Seats added.');

    render() {
        const { session, register, page, events, bookings, filters, selected, editor, busy, error, message } = this.state;
        if (!session) {
            return <AuthPage register={register} toggle={() => this.setState({ register: !register, error: '', message: '' })}
                submit={this.authenticate} busy={busy} error={error} message={message}/>;
        }
        const admin = session.user.role === 'ADMIN';
        return <div className="app-shell">
          <SiteHeader session={session} admin={admin} page={page} busy={busy} onNavigate={this.load} onLogout={this.logout}/>
          <main className="container">
            <Notice error={error} message={message}/>
            {busy && <p role="status" className="loading">Updating…</p>}
            {page === 'explore' && <ExplorePage events={events} filters={filters} selected={selected} busy={busy}
                onFilterChange={this.changeFilter} onSearch={() => this.run(() => this.refresh('explore'))}
                onReset={this.resetFilters} onSelect={id => this.setState({ selected: id })} onBook={this.bookTickets}/>}
            {page === 'bookings' && <BookingsPage items={bookings} busy={busy} cancel={this.cancelBooking}/>}
            {page === 'admin' && admin && <AdminPage items={events} editor={editor} setEditor={value => this.setState({ editor: value })}
                save={this.saveEvent} remove={this.removeEvent} addSeats={this.addSeats} busy={busy}/>}
          </main>
          <footer>EVENTFLOW <span>Designed for the moments that matter.</span></footer>
        </div>;
    }
}
