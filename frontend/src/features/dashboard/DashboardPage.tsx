import { useAuth } from "@/features/auth/useAuth";

/** Placeholder del hito M0. Los módulos llegan en M1 y M2. */
export function DashboardPage() {
  const { usuario, logout } = useAuth();

  return (
    <main className="mx-auto max-w-4xl px-6 py-10">
      <header className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">{usuario?.negocio_nombre}</h1>
          <p className="text-sm text-slate-500">
            Modalidad: {usuario?.modalidad_confirmacion} · Zona: {usuario?.zona_horaria}
          </p>
        </div>
        <button
          onClick={() => void logout()}
          className="rounded-lg border border-slate-300 px-4 py-2 text-sm"
        >
          Cerrar sesión
        </button>
      </header>

      <section className="rounded-2xl bg-white p-6 shadow">
        <h2 className="mb-2 text-lg font-medium">Hito M0 completado</h2>
        <p className="text-sm text-slate-600">
          Autenticación, contrato de API y esqueleto del panel. Los módulos de
          servicios, horarios y agenda se agregan en los hitos M1 y M2.
        </p>
      </section>
    </main>
  );
}
