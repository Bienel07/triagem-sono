"""
API do sistema de apoio à decisão clínica — Distúrbios do Sono em Crianças.

Esta API é o "motor de cálculo": aplica a Escala de Distúrbios de Sono em
Crianças (UNIFESP), calcula os escores por subescala e devolve um
relatório com interpretações e sugestões fixas (sem LLM).

A condução da conversa (perguntar item por item, decidir o que fazer
com a resposta) é responsabilidade do n8n — esta API só entra no fim,
quando todas as 26 respostas já foram coletadas.

Rodar com:
    uvicorn app.main:app --reload
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.escala_sono import QUESTOES, RespostasEscala, calcular_escores, montar_relatorio

app = FastAPI(
    title="Sistema de Apoio à Decisão Clínica — Distúrbios do Sono em Crianças",
    description="Motor de cálculo da Escala de Distúrbios de Sono em "
    "Crianças (UNIFESP): recebe as respostas, calcula os escores por "
    "subescala e devolve um relatório com interpretações e sugestões. "
    "A condução da conversa (chatbot) é feita pelo n8n.",
    version="0.3.0",
)


class RelatorioSono(BaseModel):
    escores: dict
    relatorio: dict
    aviso: str = (
        "Este relatório é gerado por um sistema de apoio baseado em regras "
        "e não substitui o julgamento clínico do profissional de saúde. "
        "O conteúdo das recomendações deve ser revisado por um profissional "
        "qualificado antes de uso real."
    )


@app.get("/escala-sono")
def obter_escala_sono():
    """
    Retorna as 26 questões da escala, em ordem, para o n8n usar como
    roteiro da conversa (uma pergunta por vez).
    """
    return {"questoes": QUESTOES, "total_questoes": len(QUESTOES)}


@app.post("/avaliar-sono", response_model=RelatorioSono)
def avaliar_sono(respostas: RespostasEscala):
    """
    Recebe as 26 respostas já coletadas (pelo n8n) e devolve os escores
    calculados junto com o relatório de interpretação/recomendações.

    Corpo esperado:
        {"respostas": {"1": 3, "2": 2, ..., "26": 1}}
    """
    escores = calcular_escores(respostas.respostas)
    relatorio = montar_relatorio(escores)

    return RelatorioSono(escores=escores, relatorio=relatorio)


@app.get("/saude")
def verificar_saude():
    return {"status": "ok"}
