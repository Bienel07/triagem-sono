"""
Escala de Distúrbios de Sono em Crianças (UNIFESP - Disciplina de
Neurologia, Neuro-Sono).

Este módulo implementa o questionário EXATAMENTE como no instrumento
validado (26 itens, escala de 1 a 5), e não usa o LLM para "inventar"
perguntas — a escala é um instrumento clínico validado, então o texto
das perguntas e a lógica de escore ficam fixos aqui.

O papel do LLM entra só DEPOIS: interpretar os escores calculados à luz
da literatura científica indexada (RAG) e sugerir possíveis condutas.
"""
from pydantic import BaseModel, Field, field_validator

# --------------------------------------------------------------------
# Itens 1 e 2 têm categorias de resposta próprias (não são "nunca...
# sempre"). Itens 3 a 26 seguem a escala padrão de frequência.
# --------------------------------------------------------------------

ESCALA_FREQUENCIA = {
    1: "Nunca",
    2: "Ocasionalmente (1 ou 2 vezes por mês)",
    3: "Algumas vezes (1 ou 2 vezes por semana)",
    4: "Quase sempre (3 ou 5 vezes por semana)",
    5: "Sempre (todos os dias)",
}

QUESTOES = [
    {
        "id": 1,
        "texto": "Quantas horas a criança dorme durante a noite?",
        "opcoes": {
            1: "9-11 horas",
            2: "8-9 horas",
            3: "7-8 horas",
            4: "5-7 horas",
            5: "Menos de 5 horas",
        },
    },
    {
        "id": 2,
        "texto": "Quanto tempo a criança demora para adormecer?",
        "opcoes": {
            1: "Menos de 15 min",
            2: "15-30 min",
            3: "30-45 min",
            4: "45-60 min",
            5: "Mais de 60 min",
        },
    },
    {"id": 3, "texto": "A criança não quer ir para a cama para dormir", "opcoes": ESCALA_FREQUENCIA},
    {"id": 4, "texto": "A criança tem dificuldade para adormecer", "opcoes": ESCALA_FREQUENCIA},
    {"id": 5, "texto": "Antes de adormecer a criança está agitada, nervosa ou sente medo", "opcoes": ESCALA_FREQUENCIA},
    {"id": 6, "texto": "A criança apresenta 'movimentos bruscos', repuxões ou tremores ao adormecer", "opcoes": ESCALA_FREQUENCIA},
    {"id": 7, "texto": "Durante a noite a criança faz movimentos rítmicos com a cabeça e corpo", "opcoes": ESCALA_FREQUENCIA},
    {"id": 8, "texto": "A criança diz que está vendo 'coisas estranhas' um pouco antes de adormecer", "opcoes": ESCALA_FREQUENCIA},
    {"id": 9, "texto": "A criança transpira muito ao adormecer", "opcoes": ESCALA_FREQUENCIA},
    {"id": 10, "texto": "A criança acorda mais de duas vezes durante a noite", "opcoes": ESCALA_FREQUENCIA},
    {"id": 11, "texto": "A criança acorda durante a noite e tem dificuldade em adormecer novamente", "opcoes": ESCALA_FREQUENCIA},
    {"id": 12, "texto": "A criança mexe-se continuamente durante o sono", "opcoes": ESCALA_FREQUENCIA},
    {"id": 13, "texto": "A criança não respira bem durante o sono", "opcoes": ESCALA_FREQUENCIA},
    {"id": 14, "texto": "A criança pára de respirar por alguns instantes durante o sono", "opcoes": ESCALA_FREQUENCIA},
    {"id": 15, "texto": "A criança ronca", "opcoes": ESCALA_FREQUENCIA},
    {"id": 16, "texto": "A criança transpira muito durante a noite", "opcoes": ESCALA_FREQUENCIA},
    {"id": 17, "texto": "A criança levanta-se e senta-se na cama ou anda enquanto dorme", "opcoes": ESCALA_FREQUENCIA},
    {"id": 18, "texto": "A criança fala durante o sono", "opcoes": ESCALA_FREQUENCIA},
    {"id": 19, "texto": "A criança range os dentes durante o sono", "opcoes": ESCALA_FREQUENCIA},
    {"id": 20, "texto": "Durante o sono a criança grita angustiada, sem conseguir acordar", "opcoes": ESCALA_FREQUENCIA},
    {"id": 21, "texto": "A criança tem pesadelos que não lembra no dia seguinte", "opcoes": ESCALA_FREQUENCIA},
    {"id": 22, "texto": "A criança tem dificuldade em acordar pela manhã", "opcoes": ESCALA_FREQUENCIA},
    {"id": 23, "texto": "Acorda cansada, pela manhã", "opcoes": ESCALA_FREQUENCIA},
    {"id": 24, "texto": "Ao acordar a criança não consegue movimentar-se ou fica como se estivesse paralisada por uns minutos", "opcoes": ESCALA_FREQUENCIA},
    {"id": 25, "texto": "A criança sente-se sonolenta durante o dia", "opcoes": ESCALA_FREQUENCIA},
    {"id": 26, "texto": "Durante o dia a criança adormece em situações inesperadas, sem avisar", "opcoes": ESCALA_FREQUENCIA},
]

IDS_VALIDOS = {q["id"] for q in QUESTOES}

# --------------------------------------------------------------------
# Subescalas: nome, itens que a compõem, e escore "aceitável" (ponto
# de corte). Acima disso, a subescala é considerada alterada.
# --------------------------------------------------------------------

SUBESCALAS = {
    "Distúrbios de Início e Manutenção do Sono": {
        "itens": [1, 2, 3, 4, 5, 10, 11],
        "corte_aceitavel": 21,
    },
    "Distúrbios Respiratórios do Sono": {
        "itens": [13, 14, 15],
        "corte_aceitavel": 6,
    },
    "Distúrbios do Despertar": {
        "itens": [17, 20, 21],
        "corte_aceitavel": 11,
    },
    "Distúrbios da Transição Sono-Vigília": {
        "itens": [6, 7, 8, 12, 18, 19],
        "corte_aceitavel": 23,
    },
    "Sonolência Excessiva Diurna": {
        "itens": [22, 23, 24, 25, 26],
        "corte_aceitavel": 19,
    },
    "Hiperidrose do Sono": {
        "itens": [9, 16],
        "corte_aceitavel": 7,
    },
}


class RespostasEscala(BaseModel):
    """Respostas do questionário: {id_da_questao: nota de 1 a 5}."""

    respostas: dict[int, int] = Field(..., description="Mapa item -> nota (1-5)")

    @field_validator("respostas")
    @classmethod
    def validar_respostas(cls, valor: dict[int, int]) -> dict[int, int]:
        faltando = IDS_VALIDOS - set(valor.keys())
        if faltando:
            raise ValueError(f"Faltam respostas para os itens: {sorted(faltando)}")

        invalidos = {k: v for k, v in valor.items() if v not in (1, 2, 3, 4, 5)}
        if invalidos:
            raise ValueError(f"Notas inválidas (devem ser 1-5): {invalidos}")

        return valor


def calcular_escores(respostas: dict[int, int]) -> dict:
    """
    Soma os escores por subescala e verifica quais estão acima do
    ponto de corte aceitável, seguindo exatamente a tabela do
    instrumento original.
    """
    resultado = {}
    escore_total = 0

    for nome, config in SUBESCALAS.items():
        soma = sum(respostas[item] for item in config["itens"])
        alterado = soma > config["corte_aceitavel"]
        resultado[nome] = {
            "escore": soma,
            "corte_aceitavel": config["corte_aceitavel"],
            "alterado": alterado,
        }
        escore_total += soma

    return {
        "subescalas": resultado,
        "escore_total": escore_total,
        "subescalas_alteradas": [
            nome for nome, dados in resultado.items() if dados["alterado"]
        ],
    }


def montar_relatorio(escores: dict) -> dict:
    """
    Monta o relatório final combinando os escores calculados com o
    conteúdo fixo de interpretação/recomendação por subescala.

    100% baseado em regras — não chama nenhum LLM. A "inteligência" do
    chatbot (condução da conversa) fica a cargo do n8n; esta função só
    traduz os números em texto acionável para o profissional.
    """
    from app.recomendacoes import RECOMENDACOES

    subescalas_alteradas = escores["subescalas_alteradas"]

    if not subescalas_alteradas:
        return {
            "resumo": (
                "Todos os escores estão dentro da faixa considerada "
                "aceitável pela escala. Não há indicação, com base neste "
                "questionário, de distúrbio de sono a investigar no "
                "momento."
            ),
            "areas_alteradas": [],
        }

    areas = []
    for nome in subescalas_alteradas:
        dados_escore = escores["subescalas"][nome]
        conteudo = RECOMENDACOES.get(nome, {})
        areas.append(
            {
                "subescala": nome,
                "escore": dados_escore["escore"],
                "corte_aceitavel": dados_escore["corte_aceitavel"],
                "interpretacao": conteudo.get("interpretacao", ""),
                "sugestoes": conteudo.get("sugestoes", []),
                "encaminhar_se": conteudo.get("encaminhar_se", ""),
            }
        )

    resumo = (
        f"{len(subescalas_alteradas)} de 6 subescalas alteradas: "
        f"{', '.join(subescalas_alteradas)}."
    )

    return {"resumo": resumo, "areas_alteradas": areas}
