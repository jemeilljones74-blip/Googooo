from pathlib import Path

MIGRATION = (
    Path(__file__).parents[1]
    / "supabase"
    / "migrations"
    / "202612240001_tenant_foundation.sql"
)


def test_project_event_trigger_uses_valid_postgres_dollar_quoting():
    sql = MIGRATION.read_text(encoding="utf-8")
    assert "as $$\nbegin" in sql
    assert "end;\n$$;\n\ndrop trigger if exists projects_record_event on public.projects;" in sql
    assert "as $\nbegin" not in sql


def test_customer_tables_enable_rls_and_have_owner_scoped_policies():
    sql = MIGRATION.read_text(encoding="utf-8")
    for table in ("profiles", "projects", "project_events"):
        assert f"alter table public.{table} enable row level security" in sql.lower()
    assert 'for select to authenticated using (user_id = (select auth.uid()))' in sql
    assert 'for select to authenticated using (owner_id = (select auth.uid()))' in sql
    assert 'for select to authenticated using (' in sql


def test_private_storage_bucket_is_not_public_and_is_user_scoped():
    sql = MIGRATION.read_text(encoding="utf-8")
    assert "values ('lumen-cad-private', 'lumen-cad-private', false" in sql
    assert "bucket_id = 'lumen-cad-private'" in sql
    assert "(storage.foldername(name))[1] = (select auth.uid())::text" in sql
    assert "create policy" in sql.lower()


def test_project_event_history_has_no_client_mutation_policy():
    sql = MIGRATION.read_text(encoding="utf-8")
    assert 'create policy "project_events_select_own"' in sql
    assert 'create policy "project_events_insert_own"' not in sql
    assert 'create policy "project_events_update_own"' not in sql
    assert 'create policy "project_events_delete_own"' not in sql
