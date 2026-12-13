import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";
import type { ReactNode } from "react";

import { apiFetch, borrarToken, guardarToken, leerToken } from "@/lib/api/client";

export interface Usuario {
  id: number;
  email: string;
  nombre: string;
  negocio_id: number;
  negocio_nombre: string;
  modalidad_confirmacion: string;
  zona_horaria: string;
}

interface LoginResponse {
  token: string;
  user: Usuario;
}

interface AuthState {
  usuario: Usuario | null;
  cargando: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [usuario, setUsuario] = useState<Usuario | null>(null);
  const [cargando, setCargando] = useState(true);

  useEffect(() => {
    if (!leerToken()) {
      setCargando(false);
      return;
    }
    apiFetch<Usuario>("/auth/me/")
      .then(setUsuario)
      .catch(() => borrarToken())
      .finally(() => setCargando(false));
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const datos = await apiFetch<LoginResponse>("/auth/login/", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    guardarToken(datos.token);
    setUsuario(datos.user);
  }, []);

  const logout = useCallback(async () => {
    try {
      await apiFetch("/auth/logout/", { method: "POST" });
    } finally {
      borrarToken();
      setUsuario(null);
    }
  }, []);

  const valor = useMemo(
    () => ({ usuario, cargando, login, logout }),
    [usuario, cargando, login, logout],
  );

  return <AuthContext.Provider value={valor}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthState {
  const contexto = useContext(AuthContext);
  if (!contexto) throw new Error("useAuth debe usarse dentro de AuthProvider");
  return contexto;
}
