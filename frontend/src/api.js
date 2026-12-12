export async function request(path, token, options = {}) {
    const response = await fetch(`/api${path}`, {
        ...options,
        headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    });
    if (response.status === 204)
        return null;
    const data = await response.json();
    if (!response.ok) {
        const message = Array.isArray(data.detail) ? data.detail.map(item => `${item.loc.at(-1)}: ${item.msg}`).join('; ') : data.detail;
        const error = new Error(message || 'Something went wrong. Please try again.');
        error.status = response.status;
        throw error;
    }
    return data;
}
export const json = (method, data) => ({ method, ...(data === undefined ? {} : { body: JSON.stringify(data) }) });
