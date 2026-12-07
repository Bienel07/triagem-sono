-- Cria o primeiro super_admin.
-- Uso: psql -U triagem -d triagem_sono -v admin_email=EMAIL -v admin_senha=SENHA < seed_admin.sql
INSERT INTO usuarios (nome, email, senha_hash, perfil, coordenador_id, ativo)
VALUES ('Administrador', lower(:'admin_email'), crypt(:'admin_senha', gen_salt('bf', 12)), 'super_admin', NULL, true)
ON CONFLICT DO NOTHING;