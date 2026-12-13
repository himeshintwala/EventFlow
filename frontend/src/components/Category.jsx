import React from 'react';
import { categories, categoryNames } from '../utils/eventCategories.js';

export default function Category({ value, onChange, all = false }) {
    return <label className="field">
      <span>Category</span>
      <select value={value} name="category" onChange={onChange} required={!all}>
        {all && <option value="">All categories</option>}
        {categories.map(item => <option key={item} value={item}>{categoryNames[item]}</option>)}
      </select>
    </label>;
}
