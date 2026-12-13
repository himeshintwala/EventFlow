import React from 'react';
import Brand from '../components/Brand.jsx';
import Field from '../components/Field.jsx';
import Notice from '../components/Notice.jsx';
import { formValues } from '../utils/forms.js';

export default function AuthPage({ register, toggle, submit, busy, error, message }) {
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
