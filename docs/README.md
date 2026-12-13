# Beauty Assistant — Documentación del proyecto

Este directorio es la **fuente de verdad** del proyecto. Contiene todo el contexto necesario para entender, decidir e implementar el producto sin depender de los PDFs originales.

## Estado

| Campo | Valor |
|---|---|
| Fase | Análisis y diseño cerrados — listo para iniciar el hito M0 |
| Versión de esta documentación | 1.0 |
| Fecha | 13 de diciembre de 2026 |
| MVP | Una profesional independiente, preparado para evolucionar a SaaS |

## Documentos fuente originales

Los PDFs se conservan en la raíz del proyecto como respaldo histórico:

- `BEAUTY ASSISTANT visión, alcance y análisis funcional.pdf` — v0.4, 11/11/2026.
- `Historias de usuario y criterios de aceptación.pdf` — v0.2, 11/11/2026.
- `MER lógico de Beauty Assistant..pdf` — 18 páginas.

Los documentos de este directorio **consolidan** esos tres archivos e incorporan las decisiones tomadas posteriormente. Cuando haya discrepancia, prevalece lo documentado aquí.

## Índice

| # | Documento | Contenido |
|---|---|---|
| 01 | [Visión y alcance](01-vision-y-alcance.md) | Problema, objetivos, usuarios, módulos del MVP, infraestructura, excluidos, criterios de éxito |
| 02 | [Historias de usuario](02-historias-de-usuario.md) | 26 HUs con prioridad y criterios de aceptación |
| 03 | [Reglas de negocio](03-reglas-de-negocio.md) | RN-01 a RN-49 y reglas transversales RT-01 a RT-14 |
| 04 | [Decisiones (ADR)](04-decisiones.md) | ADR-01 a ADR-12: decisiones de arquitectura y producto con consecuencias |
| 05 | [Modelo de datos](05-modelo-de-datos.md) | 15 entidades, atributos, cardinalidades, restricciones y traducción a Django |
| 06 | [Arquitectura](06-arquitectura.md) | Stack, capas, componentes, integraciones, seguridad, despliegue |
| 07 | [Flujos críticos](07-flujos-criticos.md) | Diagramas de secuencia de los flujos principales y de error |
| 08 | [Plan de desarrollo](08-plan-de-desarrollo.md) | Hitos M0 a M7, reparto backend/frontend, reglas de equipo y DoD |
| 09 | [API y contratos](09-api-y-contratos.md) | Convenciones REST, catálogo de endpoints, errores, OpenAPI y tipos TS |
| 10 | [Pruebas y calidad](10-pruebas-y-calidad.md) | Estrategia de pruebas, casos críticos, CI y checklist de calidad |
| 11 | [Glosario y estados](11-glossario-y-estados.md) | Vocabulario y máquinas de estado |
| 12 | [Pendientes y riesgos](12-pendientes-y-riesgos.md) | Datos que faltan, accesos necesarios y riesgos mitigados |
| 13 | [Scaffold M0](13-scaffold-m0.md) | Qué se construyó en la arquitectura inicial y cómo verificarlo |

## Convenciones de documentación

1. Los documentos numerados se leen en orden.
2. Los identificadores son estables y **nunca se reutilizan**: `HU-xx`, `RN-xx`, `RT-xx`, `ADR-xx`, `Mx`.
3. Toda decisión nueva se registra en `04-decisiones.md` y se refleja en `03-reglas-de-negocio.md` y `05-modelo-de-datos.md`.
4. Las reglas modificadas respecto al documento original se marcan con **🔄** e indican el ADR que las cambia.
5. Los diagramas usan Mermaid para poder versionarse como texto.
6. Cuando una decisión afecte al contrato de API, se actualiza además `09-api-y-contratos.md`.

## Resumen ejecutivo

Beauty Assistant automatiza la gestión de citas de profesionales independientes de belleza. La profesional administra servicios, horarios, clientas y solicitudes desde un panel web; las clientas interactúan por WhatsApp con un asistente que interpreta lenguaje natural. La IA solo interpreta y extrae datos: **el backend es la única autoridad** para validar disponibilidad y confirmar, cancelar o reprogramar citas.

Decisiones estructurales ya cerradas: una profesional por negocio, clientas registradas de forma independiente por negocio, confirmación manual por defecto, zona horaria `America/Bogota`, reprogramación híbrida según antelación, servicios especiales vigentes 72 horas y aislamiento por negocio con RLS desde el MVP.
