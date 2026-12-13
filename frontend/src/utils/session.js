export function readSession() {
    try {
        return JSON.parse(sessionStorage.getItem('eventflow-session')) || null;
    }
    catch {
        return null;
    }
}
