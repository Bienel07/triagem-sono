--
-- PostgreSQL database dump
--


-- Dumped from database version 15.19 (Debian 15.19-1.pgdg13+2)
-- Dumped by pg_dump version 15.19 (Debian 15.19-1.pgdg13+2)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: pgcrypto; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA public;


--
-- Name: EXTENSION pgcrypto; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON EXTENSION pgcrypto IS 'cryptographic functions';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: avaliacoes; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.avaliacoes (
    id integer NOT NULL,
    paciente_id integer NOT NULL,
    avaliador_id integer NOT NULL,
    coordenador_id integer NOT NULL,
    status text DEFAULT 'em_andamento'::text NOT NULL,
    pergunta_atual integer DEFAULT 1 NOT NULL,
    escore_total integer,
    iniciada_em timestamp with time zone DEFAULT now() NOT NULL,
    concluida_em timestamp with time zone,
    CONSTRAINT avaliacoes_status_check CHECK ((status = ANY (ARRAY['em_andamento'::text, 'concluida'::text])))
);


--
-- Name: avaliacoes_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.avaliacoes_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: avaliacoes_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.avaliacoes_id_seq OWNED BY public.avaliacoes.id;


--
-- Name: escores; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.escores (
    avaliacao_id integer NOT NULL,
    subescala text NOT NULL,
    escore integer NOT NULL,
    corte integer NOT NULL,
    alterado boolean NOT NULL
);


--
-- Name: pacientes; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.pacientes (
    id integer NOT NULL,
    codigo text DEFAULT ('SP-'::text || upper(substr(md5((random())::text), 1, 8))) NOT NULL,
    nome text NOT NULL,
    data_nascimento date NOT NULL,
    sexo text NOT NULL,
    coordenador_id integer NOT NULL,
    avaliador_id integer,
    criado_em timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT pacientes_sexo_check CHECK ((sexo = ANY (ARRAY['Feminino'::text, 'Masculino'::text])))
);


--
-- Name: pacientes_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.pacientes_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: pacientes_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.pacientes_id_seq OWNED BY public.pacientes.id;


--
-- Name: pareceres; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.pareceres (
    id integer NOT NULL,
    coordenador_id integer NOT NULL,
    data_inicial date NOT NULL,
    data_final date NOT NULL,
    avaliador_id integer,
    texto text NOT NULL,
    criado_em timestamp without time zone DEFAULT now() NOT NULL,
    CONSTRAINT pareceres_texto_check CHECK ((length(TRIM(BOTH FROM texto)) > 0))
);


--
-- Name: pareceres_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.pareceres_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: pareceres_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.pareceres_id_seq OWNED BY public.pareceres.id;


--
-- Name: perguntas; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.perguntas (
    item integer NOT NULL,
    texto text NOT NULL,
    opcoes text NOT NULL,
    CONSTRAINT perguntas_item_check CHECK (((item >= 1) AND (item <= 26)))
);


--
-- Name: respostas; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.respostas (
    avaliacao_id integer NOT NULL,
    item integer NOT NULL,
    nota integer NOT NULL,
    CONSTRAINT respostas_item_check CHECK (((item >= 1) AND (item <= 26))),
    CONSTRAINT respostas_nota_check CHECK (((nota >= 1) AND (nota <= 5)))
);


--
-- Name: usuarios; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.usuarios (
    id integer NOT NULL,
    nome text NOT NULL,
    email text NOT NULL,
    senha_hash text NOT NULL,
    perfil text NOT NULL,
    coordenador_id integer,
    ativo boolean DEFAULT true NOT NULL,
    criado_em timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT usuarios_perfil_check CHECK ((perfil = ANY (ARRAY['super_admin'::text, 'coordenador'::text, 'bolsista'::text])))
);


--
-- Name: usuarios_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.usuarios_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: usuarios_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.usuarios_id_seq OWNED BY public.usuarios.id;


--
-- Name: avaliacoes id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.avaliacoes ALTER COLUMN id SET DEFAULT nextval('public.avaliacoes_id_seq'::regclass);


--
-- Name: pacientes id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pacientes ALTER COLUMN id SET DEFAULT nextval('public.pacientes_id_seq'::regclass);


--
-- Name: pareceres id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pareceres ALTER COLUMN id SET DEFAULT nextval('public.pareceres_id_seq'::regclass);


--
-- Name: usuarios id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.usuarios ALTER COLUMN id SET DEFAULT nextval('public.usuarios_id_seq'::regclass);


--
-- Name: avaliacoes avaliacoes_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.avaliacoes
    ADD CONSTRAINT avaliacoes_pkey PRIMARY KEY (id);


--
-- Name: escores escores_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.escores
    ADD CONSTRAINT escores_pkey PRIMARY KEY (avaliacao_id, subescala);


--
-- Name: pacientes pacientes_codigo_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pacientes
    ADD CONSTRAINT pacientes_codigo_key UNIQUE (codigo);


--
-- Name: pacientes pacientes_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pacientes
    ADD CONSTRAINT pacientes_pkey PRIMARY KEY (id);


--
-- Name: pareceres pareceres_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pareceres
    ADD CONSTRAINT pareceres_pkey PRIMARY KEY (id);


--
-- Name: perguntas perguntas_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.perguntas
    ADD CONSTRAINT perguntas_pkey PRIMARY KEY (item);


--
-- Name: respostas respostas_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.respostas
    ADD CONSTRAINT respostas_pkey PRIMARY KEY (avaliacao_id, item);


--
-- Name: usuarios usuarios_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.usuarios
    ADD CONSTRAINT usuarios_email_key UNIQUE (email);


--
-- Name: usuarios usuarios_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.usuarios
    ADD CONSTRAINT usuarios_pkey PRIMARY KEY (id);


--
-- Name: avaliacoes avaliacoes_avaliador_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.avaliacoes
    ADD CONSTRAINT avaliacoes_avaliador_id_fkey FOREIGN KEY (avaliador_id) REFERENCES public.usuarios(id);


--
-- Name: avaliacoes avaliacoes_coordenador_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.avaliacoes
    ADD CONSTRAINT avaliacoes_coordenador_id_fkey FOREIGN KEY (coordenador_id) REFERENCES public.usuarios(id);


--
-- Name: avaliacoes avaliacoes_paciente_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.avaliacoes
    ADD CONSTRAINT avaliacoes_paciente_id_fkey FOREIGN KEY (paciente_id) REFERENCES public.pacientes(id);


--
-- Name: escores escores_avaliacao_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.escores
    ADD CONSTRAINT escores_avaliacao_id_fkey FOREIGN KEY (avaliacao_id) REFERENCES public.avaliacoes(id) ON DELETE CASCADE;


--
-- Name: pacientes pacientes_avaliador_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pacientes
    ADD CONSTRAINT pacientes_avaliador_id_fkey FOREIGN KEY (avaliador_id) REFERENCES public.usuarios(id);


--
-- Name: pacientes pacientes_coordenador_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pacientes
    ADD CONSTRAINT pacientes_coordenador_id_fkey FOREIGN KEY (coordenador_id) REFERENCES public.usuarios(id);


--
-- Name: pareceres pareceres_avaliador_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pareceres
    ADD CONSTRAINT pareceres_avaliador_id_fkey FOREIGN KEY (avaliador_id) REFERENCES public.usuarios(id);


--
-- Name: pareceres pareceres_coordenador_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.pareceres
    ADD CONSTRAINT pareceres_coordenador_id_fkey FOREIGN KEY (coordenador_id) REFERENCES public.usuarios(id);


--
-- Name: respostas respostas_avaliacao_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.respostas
    ADD CONSTRAINT respostas_avaliacao_id_fkey FOREIGN KEY (avaliacao_id) REFERENCES public.avaliacoes(id) ON DELETE CASCADE;


--
-- Name: usuarios usuarios_coordenador_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.usuarios
    ADD CONSTRAINT usuarios_coordenador_id_fkey FOREIGN KEY (coordenador_id) REFERENCES public.usuarios(id);


--
-- PostgreSQL database dump complete
--


