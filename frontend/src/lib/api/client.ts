/** Cliente HTTP. El negocio se resuelve en el backend desde el token (ADR-02). */

const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";
const TOKEN_KEY = "beautty_token";

export function buildUrl(path: string): string {
  return `${BASE_URL}${path.startsWith("/") ? path : `/${path}`}`;
}

export function guardarToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function leerToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function borrarToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    mensaje: string,
  ) {
    super(mensaje);
    this.name = "ApiError";
  }
}

export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("Content-Type", "application/json");
  const token = leerToken();
  if (token) headers.set("Authorization", `Token ${token}`);

  const respuesta = await fetch(buildUrl(path), { ...init, headers });
  if (!respuesta.ok) {
    const cuerpo = await respuesta.text();
    throw new ApiError(respuesta.status, `Error ${respuesta.status}: ${cuerpo}`);
  }
  if (respuesta.status === 204) return undefined as T;
  return (await respuesta.json()) as T;
}
