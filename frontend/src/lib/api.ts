export const API_BASE = 'http://localhost:8000';


export async function fetchPublic<T>(path: string): Promise<T> {
	const res = await fetch(`${API_BASE}${path}`, {credentials: 'include'});

	if (!res.ok){
		throw new Error("Fehler beim Abrufen der öffentlichen Daten");
	}

	return res.json();  
}

export async function login(username: string, password: string): Promise<void> {
	const res = await fetch(`${API_BASE}/login`, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json'
		},
		credentials: 'include',
		body: JSON.stringify({ username, password })
	});

	if (!res.ok) {
		let message = 'Login fehlgeschlagen';

		try {
			const error = await res.json();
			message = error.detail ?? message;
		} catch {}
		throw new Error(message);
	}
}