import { describe, expect, it } from "vitest";

import { buildUrl } from "@/lib/api/client";

describe("cliente de API", () => {
  it("compone rutas con el prefijo versionado", () => {
    expect(buildUrl("/auth/me/")).toContain("/api/v1/auth/me/");
  });
});
