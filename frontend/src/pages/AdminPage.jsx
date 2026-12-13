import React from 'react';
import Field from '../components/Field.jsx';
import EventEditor from '../components/EventEditor.jsx';
import { categoryNames } from '../utils/eventCategories.js';
import { formatMoney, formatDate } from '../utils/format.js';
import { formValues } from '../utils/forms.js';

export default function AdminPage({ items, editor, setEditor, save, remove, addSeats, busy }) {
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
            <p>{formatDate(item.startsAt)} · {item.venue}</p>
            <strong>{item.seatsAvailable} seats · {formatMoney(item.ticketPrice)}</strong>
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
