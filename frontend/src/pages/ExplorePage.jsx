import React from 'react';
import EventCard from '../components/EventCard.jsx';
import EventFilters from '../components/EventFilters.jsx';

export default function ExplorePage({ events, filters, selected, busy, onFilterChange, onSearch, onReset, onSelect, onBook }) {
    return <>
      <section className="hero">
        <div>
          <span className="eyebrow">DISCOVER · RESERVE · EXPERIENCE</span>
          <h1>Good times.<br />Great company.</h1>
          <p>Find something to look forward to. Your next experience is only a ticket away.</p>
        </div>
        <span className="hero-art" aria-hidden="true">✳</span>
      </section>
      <EventFilters filters={filters} change={onFilterChange} apply={onSearch} reset={onReset} busy={busy}/>
      <div className="section-title">
        <div>
          <span className="eyebrow ink">FIND YOUR MOMENT</span>
          <h2>Upcoming events</h2>
        </div>
        <span className="result-count">
          {`${events.length} ${events.length === 1 ? 'event' : 'events'}`}
        </span>
      </div>
      {!events.length && !busy ? <div className="empty">
        <h3>No matching events</h3>
        <p>Try a different search or reset the filters.</p>
      </div> : <div className="event-grid">
        {events.map(event => <EventCard key={event.id} event={event} selected={selected === event.id} onSelect={onSelect} onBook={onBook} busy={busy}/>)}
      </div>}
    </>;
}
