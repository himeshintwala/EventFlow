import React from 'react';
import Field from './Field.jsx';
import { categories, categoryNames } from '../utils/eventCategories.js';
import { toLocalDateInput } from '../utils/format.js';
import { formValues } from '../utils/forms.js';

export default function EventEditor({ event, save, close, busy }) {
    /** Convert browser form strings to the API's UTC timestamp and numeric fields. */
    function handleSubmit(submitEvent) {
        submitEvent.preventDefault();
        const values = formValues(submitEvent);
        save(event?.id, {
            ...values,
            startsAt: new Date(values.startsAt).toISOString(),
            ticketPrice: Number(values.ticketPrice),
            ...(!event ? { seatsAvailable: Number(values.seatsAvailable) } : {}),
        });
    }

    return <form className="editor" onSubmit={handleSubmit}>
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
        <Field label="Start date and time" name="startsAt" type="datetime-local" defaultValue={event ? toLocalDateInput(event.startsAt) : ''} required/>
        <Field label="Ticket price (₹)" name="ticketPrice" type="number" min="0" step="0.01" defaultValue={event?.ticketPrice} required/>
        {!event && <Field label="Available seats" name="seatsAvailable" type="number" min="0" step="1" defaultValue="50" required/>}
      </div>
      <button className="primary" disabled={busy}>
        {event ? 'Save changes' : 'Create event'}
      </button>
    </form>;
}
