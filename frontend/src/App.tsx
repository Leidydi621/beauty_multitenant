import type { ReactNode } from "react";
import { Navigate, Route, Routes } from "react-router-dom";

import { LoginPage } from "@/features/auth/LoginPage";
import { useAuth } from "@/features/auth/useAuth";
import { DashboardPage } from "@/features/dashboard/DashboardPage";

function RutaPrivada({ children }: { children: ReactNode }) {
  const { usuario, cargando } = useAuth();
  if (cargando) return <div className="p-8 text-slate-500">Cargando…</div>;
  if (!usuario) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/"
        element={
          <RutaPrivada>
            <DashboardPage />
          </RutaPrivada>
        }
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
