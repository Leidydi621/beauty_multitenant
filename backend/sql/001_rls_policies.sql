-- Row Level Security por negocio (ADR-02).
-- Aplicar DESPUÉS de las migraciones: python manage.py apply_rls
-- El rol de base de datos de la aplicación no debe tener BYPASSRLS.

CREATE EXTENSION IF NOT EXISTS btree_gist;

-- NEGOCIO se compara por su propia PK.
ALTER TABLE businesses_negocio ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation ON businesses_negocio;
CREATE POLICY tenant_isolation ON businesses_negocio
  USING (id = NULLIF(current_setting('app.tenant_id', true), '')::bigint)
  WITH CHECK (id = NULLIF(current_setting('app.tenant_id', true), '')::bigint);

-- El resto de tablas tenant llevan la columna negocio_id.
CREATE OR REPLACE FUNCTION apply_tenant_rls(table_name text) RETURNS void AS $$
BEGIN
  EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', table_name);
  EXECUTE format('DROP POLICY IF EXISTS tenant_isolation ON %I', table_name);
  EXECUTE format(
    'CREATE POLICY tenant_isolation ON %I '
    'USING (negocio_id = NULLIF(current_setting(''app.tenant_id'', true), '''')::bigint) '
    'WITH CHECK (negocio_id = NULLIF(current_setting(''app.tenant_id'', true), '''')::bigint)',
    table_name
  );
END;
$$ LANGUAGE plpgsql;

SELECT apply_tenant_rls('accounts_usuario');
SELECT apply_tenant_rls('clients_cliente');
SELECT apply_tenant_rls('catalog_servicio');
SELECT apply_tenant_rls('scheduling_horarioatencion');
SELECT apply_tenant_rls('scheduling_bloqueoagenda');
SELECT apply_tenant_rls('bookings_solicitudreserva');
SELECT apply_tenant_rls('bookings_cita');
SELECT apply_tenant_rls('bookings_solicitudcancelacion');
SELECT apply_tenant_rls('bookings_solicitudreprogramacion');
SELECT apply_tenant_rls('special_services_solicitudservicioespecial');
SELECT apply_tenant_rls('conversations_conversacion');
SELECT apply_tenant_rls('conversations_mensaje');
SELECT apply_tenant_rls('notifications_notificacion');
SELECT apply_tenant_rls('audit_registroauditoria');

DROP FUNCTION apply_tenant_rls(text);
