import React from 'react';
import Field from './Field.jsx';
import { categoryNames, symbols } from '../utils/eventCategories.js';
import { formatMoney, formatDate, hasStarted } from '../utils/format.js';
import { formValues } from '../utils/forms.js';

export default function EventCard({ event, selected, onSelect, onBook, busy }) {
    const disabled = event.seatsAvailable === 0 || hasStarted(event.startsAt);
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
          {formatDate(event.startsAt)}
        </span>
        <h3>{event.name}</h3>
        <p>{event.venue}</p>
        <div className="event-meta">
          <div>
            <small>FROM</small>
            <strong>
              {formatMoney(event.ticketPrice)}
            </strong>
          </div>
          <span className={`availability ${disabled ? 'sold' : ''}`}>
            {hasStarted(event.startsAt) ? 'Started' : event.seatsAvailable === 0 ? 'Sold out' : `${event.seatsAvailable} seats left`}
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
