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
-- Data for Name: perguntas; Type: TABLE DATA; Schema: public; Owner: -
--

INSERT INTO public.perguntas VALUES (1, 'Quantas horas a criança dorme durante a noite?', '1 = 9-11 horas | 2 = 8-9 horas | 3 = 7-8 horas | 4 = 5-7 horas | 5 = Menos de 5 horas');
INSERT INTO public.perguntas VALUES (2, 'Quanto tempo a criança demora para adormecer?', '1 = Menos de 15 min | 2 = 15-30 min | 3 = 30-45 min | 4 = 45-60 min | 5 = Mais de 60 min');
INSERT INTO public.perguntas VALUES (3, 'A criança não quer ir para a cama para dormir', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (4, 'A criança tem dificuldade para adormecer', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (5, 'Antes de adormecer a criança está agitada, nervosa ou sente medo', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (6, 'A criança apresenta ''movimentos bruscos'', repuxões ou tremores ao adormecer', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (7, 'Durante a noite a criança faz movimentos rítmicos com a cabeça e corpo', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (8, 'A criança diz que está vendo ''coisas estranhas'' um pouco antes de adormecer', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (9, 'A criança transpira muito ao adormecer', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (10, 'A criança acorda mais de duas vezes durante a noite', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (11, 'A criança acorda durante a noite e tem dificuldade em adormecer novamente', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (12, 'A criança mexe-se continuamente durante o sono', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (13, 'A criança não respira bem durante o sono', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (14, 'A criança pára de respirar por alguns instantes durante o sono', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (15, 'A criança ronca', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (16, 'A criança transpira muito durante a noite', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (17, 'A criança levanta-se e senta-se na cama ou anda enquanto dorme', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (18, 'A criança fala durante o sono', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (19, 'A criança range os dentes durante o sono', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (20, 'Durante o sono a criança grita angustiada, sem conseguir acordar', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (21, 'A criança tem pesadelos que não lembra no dia seguinte', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (22, 'A criança tem dificuldade em acordar pela manhã', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (23, 'Acorda cansada, pela manhã', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (24, 'Ao acordar a criança não consegue movimentar-se ou fica como se estivesse paralisada por uns minutos', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (25, 'A criança sente-se sonolenta durante o dia', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');
INSERT INTO public.perguntas VALUES (26, 'Durante o dia a criança adormece em situações inesperadas, sem avisar', '1 = Nunca | 2 = Ocasionalmente | 3 = Algumas vezes | 4 = Quase sempre | 5 = Sempre');


--
-- PostgreSQL database dump complete
--


