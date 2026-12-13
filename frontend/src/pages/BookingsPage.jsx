import React from 'react';
import { formatMoney, formatDate, hasStarted } from '../utils/format.js';

export default function BookingsPage({ items, busy, cancel }) {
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
            <p>{item.venue} · {formatDate(item.startsAt)}</p>
            <small>Booked {formatDate(item.bookedAt)}</small>
          </div>
          <div>
            <span className={`status ${item.status}`}>{item.status}</span>
            <p>
              {`${item.tickets} ${item.tickets === 1 ? 'ticket' : 'tickets'}`}
            </p>
            <strong>
              {formatMoney(item.totalPrice)}
            </strong>
          </div>
          {item.status === 'confirmed' && !hasStarted(item.startsAt) && <button className="secondary danger" disabled={busy} onClick={() => cancel(item.id)}>Cancel booking</button>}
        </article>)}
      </div>}
    </section>;
}
