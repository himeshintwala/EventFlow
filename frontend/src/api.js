export async function request(path, token, options = {}) {
    let response;
    try {
        response = await fetch(`/api${path}`, {
            ...options,
            headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
        });
    } catch {
        throw new Error('Unable to connect. Check your connection and try again.');
    }
    if (response.status === 204) return null;
    const data = await response.json().catch(() => null);
    if (!response.ok || data === null) {
        const detail = data?.detail;
        const message = Array.isArray(detail)
            ? detail.map(item => `${item.loc.at(-1)}: ${item.msg}`).join('; ')
            : detail;
        const error = new Error(message || 'The server could not complete your request. Please try again.');
        error.status = response.status;
        throw error;
    }
    return data;
}
export const json = (method, data) => ({ method, ...(data === undefined ? {} : { body: JSON.stringify(data) }) });
