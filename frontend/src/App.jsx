import React from 'react';
import { request, json } from './api.js';
const categories = ['concert', 'conference', 'sports', 'theatre'];
const categoryNames = { concert: 'Music', conference: 'Conference', sports: 'Sports', theatre: 'Theatre' };
const symbols = { concert: '♫', conference: '✳', sports: '↗', theatre: '✦' };
const money = value => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 }).format(value);
const date = value => new Date(value).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' });
const started = value => new Date(value).getTime() <= Date.now();
const formValues = event => Object.fromEntries(new FormData(event.currentTarget));
const initialFilters = { name: '', venue: '', category: '', dateFrom: '', dateTo: '', minPrice: '', maxPrice: '' };
function localDate(value) {
    const time = new Date(value);
    return new Date(time.getTime() - time.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
}
function readSession() {
    try {
        return JSON.parse(sessionStorage.getItem('eventflow-session')) || null;
    }
    catch {
        return null;
    }
}
function Brand() {
    return <div className="brand">
      <span className="brand-mark" aria-hidden="true">E</span>
      <span>event<span>flow</span><small>YOUR NEXT EXPERIENCE</small></span>
    </div>;
}
function Field({ label, ...props }) {
    return <label className="field">
      <span>{label}</span>
      <input {...props}/>
    </label>;
}
function Category({ value, onChange, all = false }) {
    return <label className="field">
      <span>Category</span>
      <select value={value} name="category" onChange={onChange} required={!all}>
        {all && <option value="">All categories</option>}
        {categories.map(item => <option key={item} value={item}>{categoryNames[item]}</option>)}
      </select>
    </label>;
}
function Notice({ error, message }) {
    return <>
      {error && <div className="notice error" role="alert">{error}</div>}
      {message && <div className="notice success" role="status">{message}</div>}
    </>;
}
function Auth({ register, toggle, submit, busy, error, message }) {
    return <main className="auth-layout">
      <section className="auth-art">
        <Brand />
        <div>
          <span className="eyebrow">THE GOOD TIMES START HERE</span>
          <h1>Go where the<br />moments are.</h1>
          <p>Discover live experiences, reserve your place and make more memories.</p>
          <div className="auth-decoration" aria-hidden="true">✦</div>
        </div>
        <small>EVENTFLOW / A BETTER WAY TO BOOK</small>
      </section>
      <section className="auth-main">
        <div className="auth-panel">
          <span className="eyebrow ink">YOUR EVENT PASSPORT</span>
          <h2>
            {register ? 'Create your account' : 'Welcome back.'}
          </h2>
          <p>
            {register ? 'Join EventFlow to discover and book events.' : 'Sign in to find your next experience.'}
          </p>
          <Notice error={error} message={message}/>
          <form className="grid gap-4" onSubmit={event => { event.preventDefault(); submit(formValues(event)); }}>
            {register && <Field label="Full name" name="name" autoComplete="name" required maxLength={100}/>}
            <Field label="Email address" name="email" type="email" autoComplete="email" required/>
            <Field label="Password" name="password" type="password" minLength={register ? 8 : 1} autoComplete={register ? 'new-password' : 'current-password'} required/>
            <button className="primary" disabled={busy}>
              {busy ? 'Please wait…' : register ? 'Create account' : 'Sign in'}
            </button>
          </form>
          <p className="auth-switch">
            {register ? 'Already have an account?' : 'New to EventFlow?'} 
            <button className="link" onClick={toggle}>
              {register ? 'Sign in' : 'Create account'}
            </button>
          </p>
        </div>
      </section>
    </main>;
}
function EventCard({ event, selected, onSelect, onBook, busy }) {
    const disabled = event.seatsAvailable === 0 || started(event.startsAt);
    return <article className="event-card">
      <div className={`event-art ${event.category}`}>
        <span className="category-pill">
          {categoryNames[event.category] || event.category}
        </span>
        <span className="art-symbol" aria-hidden="true">
          {symbols[event.category] || '✦'}
        </span>
        <span className="art-code">{event.code}</span>
      </div>
      <div className="event-body">
        <span className="event-date">
          {date(event.startsAt)}
        </span>
        <h3>{event.name}</h3>
        <p>{event.venue}</p>
        <div className="event-meta">
          <div>
            <small>FROM</small>
            <strong>
              {money(event.ticketPrice)}
            </strong>
          </div>
          <span className={`availability ${disabled ? 'sold' : ''}`}>
            {started(event.startsAt) ? 'Started' : event.seatsAvailable === 0 ? 'Sold out' : `${event.seatsAvailable} seats left`}
          </span>
        </div>
        {selected && !disabled ? <form className="booking-form" onSubmit={e => { e.preventDefault(); onBook(event.id, Number(formValues(e).tickets)); }}>
          <Field label="Tickets" name="tickets" type="number" min="1" max={event.seatsAvailable} step="1" defaultValue="1" required/>
          <button className="primary" disabled={busy}>Confirm booking</button>
          <button className="link" type="button" onClick={() => onSelect(null)}>Close</button>
        </form> : <button className="primary full" disabled={disabled || busy} onClick={() => onSelect(event.id)}>
          {disabled ? 'Unavailable' : 'Book tickets →'}
        </button>}
      </div>
    </article>;
}
function Filters({ filters, change, apply, reset, busy }) {
    return <form className="filters" onSubmit={e => { e.preventDefault(); apply(); }}>
      <div className="filter-top">
        <Field label="Search by event name" name="name" placeholder="e.g. music festival" value={filters.name} onChange={change}/>
        <Field label="Venue" name="venue" placeholder="City or venue" value={filters.venue} onChange={change}/>
        <Category all value={filters.category} onChange={change}/>
      </div>
      <div className="filter-bottom">
        <Field label="From date" name="dateFrom" type="date" value={filters.dateFrom} onChange={change}/>
        <Field label="To date" name="dateTo" type="date" value={filters.dateTo} onChange={change}/>
        <Field label="Min price (₹)" name="minPrice" type="number" min="0" step="0.01" value={filters.minPrice} onChange={change}/>
        <Field label="Max price (₹)" name="maxPrice" type="number" min="0" step="0.01" value={filters.maxPrice} onChange={change}/>
        <div className="filter-actions">
          <button className="primary" disabled={busy}>Search</button>
          <button className="secondary" type="button" onClick={reset} disabled={busy}>Reset</button>
        </div>
      </div>
    </form>;
}
function Bookings({ items, busy, cancel }) {
    return <section>
      <div className="section-title">
        <div>
          <span className="eyebrow ink">YOUR TICKET WALLET</span>
          <h1>My bookings</h1>
          <p>Everything you have reserved, in one place.</p>
        </div>
      </div>
      {!items.length ? <div className="empty">
        <h3>No bookings yet</h3>
        <p>Explore upcoming events to reserve your first ticket.</p>
      </div> : <div className="booking-list">
        {items.map(item => <article className="booking-row" key={item.id}>
          <div className="ticket-icon" aria-hidden="true">✦</div>
          <div>
            <span className="event-date">BOOKING #{item.id} · {item.eventCode}</span>
            <h3>{item.eventName}</h3>
            <p>{item.venue} · {date(item.startsAt)}</p>
            <small>Booked {date(item.bookedAt)}</small>
          </div>
          <div>
            <span className={`status ${item.status}`}>{item.status}</span>
            <p>
              {item.tickets} 
              {item.tickets === 1 ? 'ticket' : 'tickets'}
            </p>
            <strong>
              {money(item.totalPrice)}
            </strong>
          </div>
          {item.status === 'confirmed' && !started(item.startsAt) && <button className="secondary danger" disabled={busy} onClick={() => cancel(item.id)}>Cancel booking</button>}
        </article>)}
      </div>}
    </section>;
}
function EventEditor({ event, save, close, busy }) {
    return <form className="editor" onSubmit={e => { e.preventDefault(); const values = formValues(e); save(event?.id, { ...values, startsAt: new Date(values.startsAt).toISOString(), ticketPrice: Number(values.ticketPrice), ...(!event ? { seatsAvailable: Number(values.seatsAvailable) } : {}) }); }}>
      <div className="section-title">
        <h2>
          {event ? 'Edit event' : 'Create event'}
        </h2>
        <button type="button" className="link" onClick={close}>Close</button>
      </div>
      <div className="editor-grid">
        <Field label="Event code" name="code" defaultValue={event?.code} required/>
        <Field label="Event name" name="name" defaultValue={event?.name} required/>
        <Field label="Venue" name="venue" defaultValue={event?.venue} required/>
        <label className="field">
          <span>Category</span>
          <select name="category" defaultValue={event?.category || 'concert'}>
            {[...new Set([...categories, ...(event ? [event.category] : [])])].map(item => <option key={item} value={item}>
              {categoryNames[item] || item}
            </option>)}
          </select>
        </label>
        <Field label="Start date and time" name="startsAt" type="datetime-local" defaultValue={event ? localDate(event.startsAt) : ''} required/>
        <Field label="Ticket price (₹)" name="ticketPrice" type="number" min="0" step="0.01" defaultValue={event?.ticketPrice} required/>
        {!event && <Field label="Available seats" name="seatsAvailable" type="number" min="0" step="1" defaultValue="50" required/>}
      </div>
      <button className="primary" disabled={busy}>
        {event ? 'Save changes' : 'Create event'}
      </button>
    </form>;
}
function Admin({ items, editor, setEditor, save, remove, addSeats, busy }) {
    return <section>
      <div className="section-title">
        <div>
          <span className="eyebrow ink">EVENT OPERATIONS</span>
          <h1>Manage events</h1>
          <p>Create experiences and keep inventory up to date.</p>
        </div>
        <button className="primary" onClick={() => setEditor('new')}>+ New event</button>
      </div>
      {editor && <EventEditor key={editor.id || 'new'} event={editor === 'new' ? null : editor} save={save} close={() => setEditor(null)} busy={busy}/>}
      <div className="admin-list">
        {!items.length && <div className="empty">No events yet. Create one to get started.</div>}
        {items.map(item => <article className="admin-row" key={item.id}>
          <div>
            <span className="event-date">{item.code} · {categoryNames[item.category] || item.category}</span>
            <h3>{item.name}</h3>
            <p>{date(item.startsAt)} · {item.venue}</p>
            <strong>{item.seatsAvailable} seats · {money(item.ticketPrice)}</strong>
          </div>
          <div className="admin-actions">
            <form onSubmit={e => { e.preventDefault(); addSeats(item.id, Number(formValues(e).seats)); }}>
              <Field label="Add seats" aria-label={`Add seats for ${item.name}`} name="seats" type="number" min="1" step="1" defaultValue="10" required/>
              <button className="secondary" disabled={busy}>Add</button>
            </form>
            <button className="secondary" disabled={busy} onClick={() => setEditor(item)}>Edit</button>
            <button className="secondary danger" disabled={busy} onClick={() => remove(item.id)}>Delete</button>
          </div>
        </article>)}
      </div>
    </section>;
}
export default class App extends React.Component {
    state = { session: readSession(), register: false, page: 'explore', events: [], bookings: [], filters: { ...initialFilters }, selected: null, editor: null, busy: false, error: '', message: '' };
    componentDidMount() { if (this.state.session)
        this.load('explore'); this.timer = setInterval(() => this.forceUpdate(), 30000); }
    componentWillUnmount() { clearInterval(this.timer); }
    logout = () => { sessionStorage.removeItem('eventflow-session'); this.setState({ session: null, register: false, page: 'explore', events: [], bookings: [], selected: null, editor: null, filters: { ...initialFilters }, busy: false, error: '', message: '' }); };
    run = async (action) => { this.setState({ busy: true, error: '', message: '' }); try {
        await action();
    }
    catch (error) {
        if (error.status === 401 && this.state.session) {
            this.logout();
            this.setState({ error: 'Your session expired. Please sign in again.' });
        }
        else
            this.setState({ error: error.message });
    }
    finally {
        this.setState({ busy: false });
    } };
    api = (path, options) => request(path, this.state.session?.token, options);
    authenticate = data => this.run(async () => { if (this.state.register) {
        await request('/auth/register', null, json('POST', data));
        this.setState({ register: false, message: 'Account created. Sign in with your new credentials.' });
        return;
    } const session = await request('/auth/login', null, json('POST', data)); sessionStorage.setItem('eventflow-session', JSON.stringify(session)); this.setState({ session, page: 'explore' }); const events = await request('/events', session.token); this.setState({ events }); });
    searchPath = filters => { const params = new URLSearchParams(); Object.entries(filters).forEach(([key, value]) => { if (value !== '')
        params.set(key, key === 'dateFrom' ? new Date(`${value}T00:00:00`).toISOString() : key === 'dateTo' ? new Date(`${value}T23:59:59.999`).toISOString() : value); }); return params.size ? `/events/search?${params}` : '/events'; };
    refresh = async (page, filters = this.state.filters) => { if (page === 'bookings')
        this.setState({ bookings: await this.api('/bookings/me') });
    else
        this.setState({ events: await this.api(page === 'admin' ? '/events?includePast=true' : this.searchPath(filters)) }); };
    load = page => { this.setState({ page, selected: null, editor: null, events: [], bookings: [] }); return this.run(() => this.refresh(page)); };
    mutate = (path, method, data, message, confirmText) => { if (confirmText && !window.confirm(confirmText))
        return; return this.run(async () => { await this.api(path, json(method, data)); await this.refresh(this.state.page); this.setState({ selected: null, editor: null, message }); }); };
    render() {
        const { session, register, page, events, bookings, filters, selected, editor, busy, error, message } = this.state;
        if (!session)
            return <Auth register={register} toggle={() => this.setState({ register: !register, error: '', message: '' })} submit={this.authenticate} busy={busy} error={error} message={message}/>;
        const admin = session.user.role === 'ADMIN';
        return <div className="app-shell">
          <header className="site-header">
            <div className="header-inner">
              <Brand />
              <nav aria-label="Main navigation">
                {[['explore', 'Explore'], ['bookings', 'My bookings'], ...(admin ? [['admin', 'Admin']] : [])].map(([key, label]) => <button key={key} disabled={busy} className={page === key ? 'active' : ''} onClick={() => this.load(key)}>{label}</button>)}
              </nav>
              <div className="account">
                <span>
                  {session.user.name.split(' ')[0]}
                  {admin ? ' · Admin' : ''}
                </span>
                <button className="secondary" disabled={busy} onClick={this.logout}>Sign out</button>
              </div>
            </div>
          </header>
          <main className="container">
            <Notice error={error} message={message}/>
            {busy && <p role="status" className="loading">Updating…</p>}
            {page === 'explore' && <>
              <section className="hero">
                <div>
                  <span className="eyebrow">DISCOVER · RESERVE · EXPERIENCE</span>
                  <h1>Good times.<br />Great company.</h1>
                  <p>Find something to look forward to. Your next experience is only a ticket away.</p>
                </div>
                <span className="hero-art" aria-hidden="true">✳</span>
              </section>
              <Filters filters={filters} change={e => this.setState({ filters: { ...filters, [e.target.name]: e.target.value } })} apply={() => this.run(() => this.refresh('explore'))} reset={() => { this.setState({ filters: { ...initialFilters } }); this.run(() => this.refresh('explore', initialFilters)); }} busy={busy}/>
              <div className="section-title">
                <div>
                  <span className="eyebrow ink">FIND YOUR MOMENT</span>
                  <h2>Upcoming events</h2>
                </div>
                <span className="result-count">
                  {events.length} 
                  {events.length === 1 ? 'event' : 'events'}
                </span>
              </div>
              {!events.length && !busy ? <div className="empty">
                <h3>No matching events</h3>
                <p>Try a different search or reset the filters.</p>
              </div> : <div className="event-grid">
                {events.map(event => <EventCard key={event.id} event={event} selected={selected === event.id} onSelect={id => this.setState({ selected: id })} onBook={(id, tickets) => this.mutate(`/events/${id}/book`, 'POST', { tickets }, 'Booking confirmed! View your tickets in My bookings.')} busy={busy}/>)}
              </div>}
            </>}
            {page === 'bookings' && <Bookings items={bookings} busy={busy} cancel={id => this.mutate(`/bookings/${id}/cancel`, 'POST', undefined, 'Booking cancelled. Seats have been returned.', 'Cancel this booking?')}/>}
            {page === 'admin' && admin && <Admin items={events} editor={editor} setEditor={value => this.setState({ editor: value })} save={(id, data) => this.mutate(id ? `/events/${id}` : '/events', id ? 'PUT' : 'POST', data, id ? 'Event updated.' : 'Event created.')} remove={id => this.mutate(`/events/${id}`, 'DELETE', undefined, 'Event deleted.', 'Delete this event?')} addSeats={(id, seats) => this.mutate(`/events/${id}/add-seats`, 'POST', { seats }, 'Seats added.')} busy={busy}/>}
          </main>
          <footer>EVENTFLOW <span>Designed for the moments that matter.</span></footer>
        </div>;
    }
}
