import requests
import streamlit as st

st.set_page_config(page_title="Triagem do Sono", layout="wide")

N8N_URL = st.secrets["N8N_URL"]
N8N_TOKEN = st.secrets["N8N_TOKEN"]
CABECALHO = {"X-API-Token": N8N_TOKEN, "Content-Type": "application/json"}


def chamar_n8n(caminho, dados):
    """Envia um POST ao webhook do n8n e devolve (status, json)."""
    try:
        r = requests.post(f"{N8N_URL}/{caminho}", json=dados,
                          headers=CABECALHO, timeout=20)
        try:
            corpo = r.json()
        except ValueError:
            corpo = {}
        return r.status_code, corpo
    except requests.RequestException:
        return 0, {"erro": "Não foi possível falar com o n8n."}


def tela_login():
    st.title("Triagem de Distúrbios do Sono")
    st.caption("Entre com seu e-mail e senha.")
    with st.form("form_login"):
        email = st.text_input("E-mail")
        senha = st.text_input("Senha", type="password")
        entrar = st.form_submit_button("Entrar")
    if entrar:
        status, corpo = chamar_n8n("login", {"email": email, "senha": senha})
        if status == 200:
            st.session_state["usuario"] = corpo
            st.rerun()
        elif status == 401:
            st.error("E-mail ou senha incorretos.")
        else:
            st.error("Erro ao entrar. Tente de novo.")


from datetime import date

import pandas as pd


def calcular_idade(nascimento):
    """Idade em anos a partir de 'AAAA-MM-DD'."""
    try:
        n = date.fromisoformat(str(nascimento)[:10])
    except ValueError:
        return None
    hoje = date.today()
    return hoje.year - n.year - ((hoje.month, hoje.day) < (n.month, n.day))

def formulario_novo_paciente(usuario):
    bolsistas = []
    if usuario["perfil"] == "coordenador":
        st_u, corpo_u = chamar_n8n("usuarios-listar", {"usuario_id": usuario["id"]})
        if st_u == 200:
            bolsistas = [u for u in corpo_u.get("usuarios", [])
                         if u["perfil"] == "bolsista" and u["ativo"]]

    with st.expander("Novo paciente"):
        if usuario["perfil"] == "coordenador" and not bolsistas:
            st.info("Cadastre um bolsista na tela Usuários antes de cadastrar pacientes.")
            return
        with st.form("form_novo_paciente", clear_on_submit=True):
            nome = st.text_input("Nome da criança")
            nascimento = st.date_input(
                "Data de nascimento",
                value=date.today(),
                min_value=date(2005, 1, 1),
                max_value=date.today(),
                format="DD/MM/YYYY",
            )
            sexo = st.selectbox("Sexo", ["Feminino", "Masculino"])
            responsavel = None
            if usuario["perfil"] == "coordenador":
                responsavel = st.selectbox(
                    "Bolsista responsável", bolsistas, format_func=lambda u: u["nome"]
                )
            salvar = st.form_submit_button("Cadastrar")
        if salvar:
            if not nome.strip():
                st.error("Informe o nome da criança.")
            elif nascimento >= date.today():
                st.error("Informe a data de nascimento da criança.")
            else:
                status, corpo = chamar_n8n("pacientes-cadastrar", {
                    "usuario_id": usuario["id"],
                    "nome": nome.strip(),
                    "data_nascimento": nascimento.isoformat(),
                    "sexo": sexo,
                    "avaliador_id": responsavel["id"] if responsavel else 0,
                })
                if status == 200 and corpo.get("ok"):
                    st.success(f"Paciente cadastrado. Código: {corpo['paciente']['codigo']}")
                else:
                    st.error("Não foi possível cadastrar.")

def carregar_bolsistas(usuario):
    """Devolve (bolsistas ativos, {id: nome}) para coordenador e super_admin."""
    if usuario["perfil"] not in ("coordenador", "super_admin"):
        return [], {}
    status, corpo = chamar_n8n("usuarios-listar", {"usuario_id": usuario["id"]})
    if status != 200:
        return [], {}
    todos = [u for u in corpo.get("usuarios", []) if u["perfil"] == "bolsista"]
    nomes = {u["id"]: u["nome"] for u in todos}
    ativos = [u for u in todos if u["ativo"]]
    return ativos, nomes


def secao_trocar_responsavel(usuario, pacientes, bolsistas, nomes):
    st.subheader("Trocar responsável")
    aviso = st.session_state.pop("aviso_troca", None)
    if aviso:
        st.success(aviso)
    if len(bolsistas) < 2:
        st.info("É preciso ter pelo menos dois bolsistas ativos no grupo para trocar o responsável.")
        return
    with st.form("form_trocar", clear_on_submit=True):
        paciente = st.selectbox(
            "Paciente", pacientes,
            format_func=lambda p: f"{p['codigo']} - {p['nome']} (atual: {nomes.get(p['avaliador_id'], '-')})",
        )
        novo = st.selectbox("Novo responsável", bolsistas, format_func=lambda u: u["nome"])
        trocar = st.form_submit_button("Trocar responsável")
    if trocar:
        if novo["id"] == paciente["avaliador_id"]:
            st.warning("Este bolsista já é o responsável por esse paciente.")
        else:
            status, corpo = chamar_n8n("pacientes-trocar-responsavel", {
                "usuario_id": usuario["id"],
                "paciente_id": paciente["id"],
                "avaliador_id": novo["id"],
            })
            if status == 200 and corpo.get("ok"):
                st.session_state["aviso_troca"] = (
                    f"{paciente['codigo']} agora está com {novo['nome']}."
                )
                st.rerun()
            else:
                st.error("Não foi possível trocar o responsável.")


def tela_pacientes(usuario):
    st.title("Gerenciamento de Crianças")
    st.caption("Registrar e gerenciar crianças no sistema.")

    if usuario["perfil"] in ("bolsista", "coordenador"):
        formulario_novo_paciente(usuario)

    status, corpo = chamar_n8n("pacientes-listar", {"usuario_id": usuario["id"]})
    if status != 200:
        st.error("Não foi possível carregar os pacientes.")
        return

    pacientes = corpo.get("pacientes", [])
    bolsistas, nomes = carregar_bolsistas(usuario)
    busca = st.text_input("Buscar por nome ou código", placeholder="Buscar...")
    if busca:
        b = busca.lower()
        pacientes = [p for p in pacientes
                     if b in p["nome"].lower() or b in p["codigo"].lower()]

    st.subheader(f"Crianças Registradas ({len(pacientes)})")
    if not pacientes:
        st.info("Nenhum paciente encontrado.")
        return

    tabela = pd.DataFrame([{
        "Nome": p["nome"],
        "Idade": f"{calcular_idade(p['data_nascimento'])} anos",
        "Sexo": p["sexo"],
        "Código": p["codigo"],
        "Status": "Avaliada" if p["situacao"] == "concluida" else "Pendente",
    } for p in pacientes])
    if usuario["perfil"] in ("coordenador", "super_admin"):
        tabela.insert(4, "Responsável", [nomes.get(p["avaliador_id"], "-") for p in pacientes])
    st.dataframe(tabela, use_container_width=True, hide_index=True)
    if usuario["perfil"] == "coordenador":
        secao_trocar_responsavel(usuario, pacientes, bolsistas, nomes)

def separar_opcoes(texto):
    """Transforma '1 = 9-11 horas | 2 = 8-9 horas' em [(1, '9-11 horas'), ...]."""
    resultado = []
    for parte in str(texto).split("|"):
        nota, _, descricao = parte.partition("=")
        resultado.append((int(nota.strip()), descricao.strip()))
    return resultado


def tela_questionario(usuario):
    st.title("Questionário")
    st.caption("Escala de Distúrbios de Sono em Crianças.")

    pergunta = st.session_state.get("pergunta")
    resultado = st.session_state.get("resultado")

        # 3) Avaliação concluída
    if resultado:
        st.success("Avaliação concluída.")
        st.metric("Escore total", resultado["escore_total"])

        status, corpo = chamar_n8n("avaliacao-resultado", {
            "avaliacao_id": resultado["avaliacao_id"],
            "usuario_id": usuario["id"],
        })
        if status == 200 and corpo.get("subescalas"):
            tabela = pd.DataFrame([{
                "Subescala": s["subescala"],
                "Escore": s["escore"],
                "Ponto de corte": s["corte"],
                "Resultado": "Alterado" if s["alterado"] else "Normal",
            } for s in corpo["subescalas"]])
            st.dataframe(tabela, use_container_width=True, hide_index=True)
        else:
            st.warning("Não foi possível carregar os escores por subescala.")

        if st.button("Nova avaliação"):
            st.session_state.pop("resultado", None)
            st.rerun()
        return

    # 2) Respondendo
    if pergunta:
        st.progress(pergunta["item"] / 26, text=f"Pergunta {pergunta['item']} de 26")
        st.subheader(pergunta["texto"])
        for nota, descricao in separar_opcoes(pergunta["opcoes"]):
            if st.button(f"{nota} = {descricao}", key=f"op_{pergunta['item']}_{nota}",
                         use_container_width=True):
                status, corpo = chamar_n8n("avaliacao-responder", {
                    "avaliacao_id": pergunta["avaliacao_id"],
                    "avaliador_id": usuario["id"],
                    "nota": nota,
                })
                if status != 200:
                    st.error("Não foi possível registrar a resposta.")
                elif corpo.get("fim"):
                    st.session_state.pop("pergunta", None)
                    st.session_state["resultado"] = corpo
                    st.rerun()
                else:
                    st.session_state["pergunta"] = corpo
                    st.rerun()
        return

    # 1) Escolher paciente
    status, corpo = chamar_n8n("pacientes-listar", {"usuario_id": usuario["id"]})
    if status != 200:
        st.error("Não foi possível carregar os pacientes.")
        return
    pacientes = [p for p in corpo.get("pacientes", [])
                 if p["avaliador_id"] == usuario["id"]]
    if not pacientes:
        st.info("Você não tem pacientes atribuídos para avaliar.")
        return
    escolhido = st.selectbox("Paciente", pacientes,
                             format_func=lambda p: f"{p['codigo']} - {p['nome']}")
    if st.button("Iniciar avaliação"):
        status, corpo = chamar_n8n("avaliacao-iniciar", {
            "paciente_id": escolhido["id"],
            "avaliador_id": usuario["id"],
        })
        if status == 200:
            st.session_state["pergunta"] = corpo
            st.rerun()
        else:
            st.error("Não foi possível iniciar a avaliação.")

def secao_parecer(usuario, inicio, fim, avaliador_id):
    if usuario["perfil"] not in ("coordenador", "super_admin"):
        return
    st.subheader("Parecer do coordenador")


    if usuario["perfil"] == "coordenador":
        st.caption("Use o código do paciente (SP-...), nunca o nome da criança.")
        with st.form("form_parecer", clear_on_submit=True):
            texto = st.text_area("Parecer sobre este relatório", max_chars=5000)
            salvar = st.form_submit_button("Salvar parecer")
        if salvar:
            if not texto.strip():
                st.error("Escreva o parecer antes de salvar.")
            else:
                status, corpo = chamar_n8n("pareceres-salvar", {
                    "usuario_id": usuario["id"],
                    "data_inicial": inicio.isoformat(),
                    "data_final": fim.isoformat(),
                    "avaliador_id": avaliador_id,
                    "texto": texto.strip(),
                })
                if status == 200 and corpo.get("ok"):
                    st.success("Parecer salvo.")
                else:
                    st.error("Não foi possível salvar o parecer.")

    if usuario["perfil"] in ("coordenador", "super_admin"):
        status, corpo = chamar_n8n("pareceres-listar", {"usuario_id": usuario["id"]})
        if status != 200:
            st.error("Não foi possível carregar os pareceres.")
            return
        pareceres = corpo.get("pareceres", [])
        if not pareceres:
            st.info("Nenhum parecer escrito ainda.")
            return
        st.caption("Pareceres anteriores")
        for p in pareceres:
            data = str(p["criado_em"])[:10]
            ini = date.fromisoformat(str(p["data_inicial"])[:10]).strftime("%d/%m/%Y")
            fim_p = date.fromisoformat(str(p["data_final"])[:10]).strftime("%d/%m/%Y")
            with st.expander(f"{data} - {p['autor']} - {ini} a {fim_p} - {p['bolsista']}"):
                st.write(p["texto"])

def tela_relatorios(usuario):
    st.title("Relatórios")
    st.caption("Resumo das avaliações concluídas.")

    col1, col2 = st.columns(2)
    inicio = col1.date_input("Data inicial", value=date(date.today().year, 1, 1), format="DD/MM/YYYY")
    fim = col2.date_input("Data final", value=date.today(), format="DD/MM/YYYY")

    if inicio > fim:
        st.error("A data inicial não pode ser maior que a data final.")
        return
    avaliador_id = 0
    if usuario["perfil"] in ("coordenador", "super_admin"):
        st_u, corpo_u = chamar_n8n("usuarios-listar", {"usuario_id": usuario["id"]})
        bolsistas = [u for u in corpo_u.get("usuarios", []) if u["perfil"] == "bolsista"] if st_u == 200 else []
        opcoes = [{"id": 0, "nome": "Todos os bolsistas"}] + bolsistas
        escolhido = st.selectbox("Bolsista", opcoes, format_func=lambda u: u["nome"])
        avaliador_id = escolhido["id"]

    status, corpo = chamar_n8n("relatorio-resumo", {
        "usuario_id": usuario["id"],
        "data_inicial": inicio.isoformat(),
        "data_final": fim.isoformat(),
        "avaliador_id": avaliador_id,
    })
    if status != 200:
        st.error("Não foi possível carregar o relatório.")
        return

    c1, c2 = st.columns(2)
    c1.metric("Total de Avaliações", corpo["total"])
    c2.metric("Pontuação Média", corpo["escore_medio"])

    avaliacoes = corpo["avaliacoes"]
    if not avaliacoes:
        st.info("Nenhuma avaliação no período.")
        return

    tabela = pd.DataFrame([{
        "Data": a["data"],
        "Código": a["codigo"],
        "Avaliador": a["avaliador"],
        "Escore total": a["escore_total"],
    } for a in avaliacoes])
    st.dataframe(tabela, use_container_width=True, hide_index=True)
    csv = tabela.to_csv(index=False, sep=";").encode("utf-8-sig")
    st.download_button(
        "Exportar CSV",
        data=csv,
        file_name=f"relatorio_{inicio.isoformat()}_{fim.isoformat()}.csv",
        mime="text/csv",
    )

    st.subheader("Gráficos")
    st_g, graf = chamar_n8n("relatorio-graficos", {
        "usuario_id": usuario["id"],
        "data_inicial": inicio.isoformat(),
        "data_final": fim.isoformat(),
        "avaliador_id": avaliador_id,
    })

    if st_g != 200:
        st.error("Não foi possível carregar os gráficos.")
    else:
        g1, g2 = st.columns(2)
        with g1:
            st.caption("Avaliações concluídas por bolsista")
            if graf["por_bolsista"]:
                df_b = pd.DataFrame(graf["por_bolsista"]).set_index("avaliador")
                st.bar_chart(df_b["total"])
        with g2:
            st.caption("Avaliações com alteração por subescala")
            if graf["por_subescala"]:
                df_s = pd.DataFrame(graf["por_subescala"]).set_index("subescala")
                st.bar_chart(df_s["alteradas"], horizontal=True)
    secao_parecer(usuario, inicio, fim, avaliador_id)

def formulario_novo_usuario(usuario):
    rotulo = "Novo coordenador" if usuario["perfil"] == "super_admin" else "Novo bolsista"
    with st.expander(rotulo):
        with st.form("form_novo_usuario", clear_on_submit=True):
            nome = st.text_input("Nome")
            email = st.text_input("E-mail")
            senha = st.text_input("Senha (mínimo 8 caracteres)", type="password")
            salvar = st.form_submit_button("Cadastrar")
        if salvar:
            if not nome.strip() or not email.strip():
                st.error("Informe nome e e-mail.")
            elif len(senha) < 8:
                st.error("A senha deve ter pelo menos 8 caracteres.")
            else:
                status, corpo = chamar_n8n("usuarios-cadastrar", {
                    "usuario_id": usuario["id"],
                    "nome": nome.strip(),
                    "email": email.strip(),
                    "senha": senha,
                })
                if status == 200 and corpo.get("ok"):
                    st.success(f"Usuário cadastrado: {corpo['usuario']['nome']}")
                else:
                    st.error("Não foi possível cadastrar. Verifique se o e-mail já existe.")


def tela_usuarios(usuario):
    st.title("Gerenciamento de Usuários")
    st.caption("Gerenciar usuários do sistema e suas permissões.")

    if usuario["perfil"] not in ("super_admin", "coordenador"):
        st.info("Você não tem acesso a esta tela.")
        return

    formulario_novo_usuario(usuario)

    status, corpo = chamar_n8n("usuarios-listar", {"usuario_id": usuario["id"]})
    if status != 200:
        st.error("Não foi possível carregar os usuários.")
        return
    usuarios = corpo.get("usuarios", [])
    st.subheader(f"Usuários do Sistema ({len(usuarios)})")
    if not usuarios:
        st.info("Nenhum usuário encontrado.")
        return
    tabela = pd.DataFrame([{
        "Nome": u["nome"],
        "E-mail": u["email"],
        "Função": u["perfil"],
        "Status": "Ativo" if u["ativo"] else "Inativo",
    } for u in usuarios])
    st.dataframe(tabela, use_container_width=True, hide_index=True)

def tela_dashboard(usuario):
    st.title("Dashboard")
    st.caption("Visão geral das crianças e avaliações.")

    status, corpo = chamar_n8n("dashboard-resumo", {"usuario_id": usuario["id"]})
    if status != 200:
        st.error("Não foi possível carregar o dashboard.")
        return

    c1, c2 = st.columns(2)
    c1.metric("Crianças cadastradas", corpo["pacientes"])
    c2.metric("Avaliações concluídas", corpo["concluidas"])
    c3, c4 = st.columns(2)
    c3.metric("Pacientes pendentes", corpo["pendentes"])
    c4.metric("Avaliações com alteração", corpo["com_alteracao"])

def tela_principal():
    usuario = st.session_state["usuario"]
    st.sidebar.write(f"**{usuario['nome']}**")
    st.sidebar.caption(usuario["perfil"])

    opcoes_menu = ["Dashboard", "Pacientes", "Questionário", "Relatórios"]
    if usuario["perfil"] in ("super_admin", "coordenador"):
        opcoes_menu.append("Usuários")
    menu = st.sidebar.radio("Menu", opcoes_menu, label_visibility="collapsed")
    if st.sidebar.button("Sair"):
        del st.session_state["usuario"]
        st.rerun()

    if menu == "Dashboard":
        tela_dashboard(usuario)
    elif menu == "Pacientes":
        tela_pacientes(usuario)
    elif menu == "Questionário":
        tela_questionario(usuario)
    elif menu == "Relatórios":
        tela_relatorios(usuario)
    elif menu == "Usuários":
        tela_usuarios(usuario)

if "usuario" not in st.session_state:
    tela_login()
else:
    tela_principal()