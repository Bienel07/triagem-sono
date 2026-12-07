"""
Conteúdo clínico fixo, por subescala, usado para montar o relatório sem
depender de nenhum LLM.

IMPORTANTE: o texto abaixo é um ponto de partida genérico para o
protótipo. Antes de qualquer uso real, a equipe deve validar e ajustar
este conteúdo com um profissional de saúde qualificado (o orientador do
projeto, por exemplo) e com base nas referências científicas que vocês
forem indexar/citar. Trate isso como um rascunho a ser revisado, não
como conteúdo clínico pronto.
"""

RECOMENDACOES = {
    "Distúrbios de Início e Manutenção do Sono": {
        "interpretacao": (
            "Escore elevado sugere dificuldade da criança para iniciar o "
            "sono e/ou manter o sono ao longo da noite (múltiplos "
            "despertares)."
        ),
        "sugestoes": [
            "Investigar rotina e higiene do sono (horários irregulares, uso "
            "de telas antes de dormir, ambiente inadequado)",
            "Avaliar presença de ansiedade ou medos associados ao momento "
            "de dormir",
            "Considerar diário de sono por 1-2 semanas para mapear o "
            "padrão antes de intervenções",
        ],
        "encaminhar_se": (
            "os sintomas persistirem após ajustes de rotina, ou houver "
            "impacto relevante no funcionamento diurno da criança/família"
        ),
    },
    "Distúrbios Respiratórios do Sono": {
        "interpretacao": (
            "Escore elevado (ronco, pausas respiratórias, respiração "
            "difícil durante o sono) é um sinal de alerta para distúrbios "
            "respiratórios do sono, incluindo apneia obstrutiva."
        ),
        "sugestoes": [
            "Investigar hipertrofia de amígdalas/adenoide",
            "Avaliar histórico de respiração bucal, alergias e infecções "
            "respiratórias de repetição",
        ],
        "encaminhar_se": (
            "houver relato de pausas respiratórias observadas pelos pais, "
            "ronco frequente ou sinais de esforço respiratório — "
            "encaminhamento para otorrinolaringologista e/ou avaliação "
            "de polissonografia é prioritário"
        ),
    },
    "Distúrbios do Despertar": {
        "interpretacao": (
            "Escore elevado sugere parassonias do despertar (sonambulismo, "
            "terrores noturnos) ou pesadelos frequentes."
        ),
        "sugestoes": [
            "Reforçar segurança do ambiente de sono (risco de quedas/"
            "lesões em episódios de sonambulismo)",
            "Investigar fatores que aumentam parassonias: privação de "
            "sono, febre, estresse",
        ],
        "encaminhar_se": (
            "os episódios forem frequentes, associados a risco de lesão, "
            "ou persistirem além da faixa etária típica"
        ),
    },
    "Distúrbios da Transição Sono-Vigília": {
        "interpretacao": (
            "Escore elevado indica movimentos ou comportamentos anormais "
            "na transição entre vigília e sono (movimentos rítmicos, "
            "falar/ranger dentes durante o sono)."
        ),
        "sugestoes": [
            "Diferenciar bruxismo do sono de outras causas (avaliação "
            "odontológica pode ser útil)",
            "Observar se os movimentos rítmicos causam despertares ou "
            "prejuízo ao sono",
        ],
        "encaminhar_se": (
            "houver sinais de desgaste dentário (sugestivo de bruxismo) "
            "ou os movimentos interferirem na qualidade do sono"
        ),
    },
    "Sonolência Excessiva Diurna": {
        "interpretacao": (
            "Escore elevado indica sonolência ou cansaço excessivo durante "
            "o dia, o que pode ser consequência de má qualidade do sono "
            "noturno (de qualquer origem) ou de um distúrbio primário do "
            "sono."
        ),
        "sugestoes": [
            "Correlacionar com as demais subescalas: sonolência diurna "
            "costuma ser CONSEQUÊNCIA de outro distúrbio (respiratório, "
            "insônia, etc.), não uma causa isolada",
            "Avaliar impacto no desempenho escolar e comportamento",
        ],
        "encaminhar_se": (
            "a sonolência for incapacitante ou não houver explicação "
            "clara nas demais subescalas (possível investigação de "
            "narcolepsia ou outras causas primárias)"
        ),
    },
    "Hiperidrose do Sono": {
        "interpretacao": (
            "Escore elevado indica sudorese excessiva durante o sono, "
            "achado comum e frequentemente benigno em crianças, mas que "
            "pode também se associar a distúrbios respiratórios do sono."
        ),
        "sugestoes": [
            "Avaliar em conjunto com a subescala de distúrbios "
            "respiratórios — sudorese associada a ronco/pausas "
            "respiratórias merece atenção maior",
            "Descartar causas ambientais simples (temperatura do quarto, "
            "excesso de roupas de cama)",
        ],
        "encaminhar_se": (
            "a hiperidrose vier acompanhada de outros sinais de alerta "
            "respiratórios, ou for muito intensa e persistente"
        ),
    },
}
