export const initialFilters = { name: '', venue: '', category: '', dateFrom: '', dateTo: '', minPrice: '', maxPrice: '' };

/** Convert local calendar dates to inclusive UTC search bounds. */
export function buildSearchPath(filters) {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
        if (value !== '') {
            const normalized = key === 'dateFrom'
                ? new Date(`${value}T00:00:00`).toISOString()
                : key === 'dateTo'
                    ? new Date(`${value}T23:59:59.999`).toISOString()
                    : value;
            params.set(key, normalized);
        }
    });
    return params.size ? `/events/search?${params}` : '/events';
}
