import { http, HttpResponse } from "msw";

/** Mocks para desarrollar el panel sin backend (plan de desarrollo, regla 3). */
const USUARIO_MOCK = {
  id: 1,
  email: "admin@beautty.test",
  nombre: "Profesional de prueba",
  negocio_id: 1,
  negocio_nombre: "Beauty Studio (mock)",
  modalidad_confirmacion: "MANUAL",
  zona_horaria: "America/Bogota",
};

export const handlers = [
  http.post(/\/api\/v1\/auth\/login\/?$/, async ({ request }) => {
    const cuerpo = (await request.json()) as { email?: string };
    if (!cuerpo.email) {
      return HttpResponse.json({ detail: "Falta email" }, { status: 400 });
    }
    return HttpResponse.json({
      token: "token-de-prueba",
      user: { ...USUARIO_MOCK, email: cuerpo.email },
    });
  }),
  http.get(/\/api\/v1\/auth\/me\/?$/, () => HttpResponse.json(USUARIO_MOCK)),
  http.post(
    /\/api\/v1\/auth\/logout\/?$/,
    () => new HttpResponse(null, { status: 204 }),
  ),
];
