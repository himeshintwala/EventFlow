import React from 'react';
import Field from './Field.jsx';
import Category from './Category.jsx';

export default function EventFilters({ filters, change, apply, reset, busy }) {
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
