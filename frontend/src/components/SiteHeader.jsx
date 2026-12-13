import React from 'react';
import Brand from './Brand.jsx';

export default function SiteHeader({ session, admin, page, busy, onNavigate, onLogout }) {
    return <header className="site-header">
      <div className="header-inner">
        <Brand />
        <nav aria-label="Main navigation">
          {[['explore', 'Explore'], ['bookings', 'My bookings'], ...(admin ? [['admin', 'Admin']] : [])].map(([key, label]) => <button key={key} disabled={busy} className={page === key ? 'active' : ''} onClick={() => onNavigate(key)}>{label}</button>)}
        </nav>
        <div className="account">
          <span>
            {session.user.name.split(' ')[0]}
            {admin ? ' · Admin' : ''}
          </span>
          <button className="secondary" disabled={busy} onClick={onLogout}>Sign out</button>
        </div>
      </div>
    </header>;
}
