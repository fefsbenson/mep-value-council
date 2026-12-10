# Tom, Linguagem e Dados Fixos

## Registro

Técnico-formal, direto, sem redundâncias. O leitor é síndico/conselho ou cliente
corporativo — o documento tem peso de parecer de engenharia e vai com assinatura
e CREA.

## Proibições absolutas

- ❌ Exclamações ("!")
- ❌ CAPS LOCK em frases inteiras ("NÃO CABE", "IMPOSSÍVEL")
- ❌ Linguagem informal ou alarmista ("bomba-relógio", "CABE/NÃO CABE", "semáforo")
- ❌ Palavra "trafo" — usar sempre "transformador"
- ❌ Emojis (ReportLab não renderiza)

## Uso correto (vocabulário preferido)

- ✅ "ampacidade" (não "capacidade do cabo")
- ✅ "configura-se como" / "inviabiliza" / "admite no máximo"
- ✅ "não é viável a instalação" (não "NÃO CABE")
- ✅ "apresenta riscos legais e patrimoniais significativos" (não "bomba-relógio")
- ✅ "TETO ABSOLUTO" e nomes técnicos podem ficar em caixa-alta como rótulo, não
  como frase
- ✅ termos técnicos precisos com concordância gramatical correta

## Estrutura típica de um estudo de viabilidade

Ordem validada no v36 (28 páginas):

1. Objetivo (com a pergunta central em box `key-question` + nota terminológica)
2. Dados do Empreendimento (entrada de energia, distribuição, premissas de cálculo)
3. Capacidade Estimada da Entrada (com disclaimer de origem dos dados)
4. Cenário A — via conjuntos de medição (3 camadas: determinística / reserva / validação)
5. Cenário B — via QGBT-ADM
6. Cenário C — via barramento (recomendado)
7. Comparativo dos cenários (scenario cards + tabela)
8. Plano de Ação (phase-timeline + tabelas de fases)
9. Adequações Obrigatórias (cards ADQ com badge de norma)
10. Opções de Caminho (opções 1–4 + comparativo)
11. Notas Técnicas Complementares
12. Conclusões (resumo por cenário)
13. Limitações e Disclaimers + Responsabilidade Técnica (assinaturas)

## Camadas de análise (padrão de profundidade)

Toda análise de demanda segue 3 camadas, sempre nomeadas:
1. **Determinística** — inferência do dimensionamento original / cálculo pela norma.
2. **Estimativa de reserva** — simulação da folga real com perfil de carga típico.
3. **Validação recomendada** — medição instrumentada (analisador de energia, 7 dias).

## Responsabilidade técnica

O responsável padrão vem da marca (`responsavel.nome`, `responsavel.registro`,
`responsavel.cargo` no `marca/marca.yaml`) e aparece na capa ("ELABORADO POR") e no
bloco de assinaturas. Um segundo signatário (sócio, parceiro) entra em `signatures`
do `meta.yaml` da obra. Confirmar com o operador quem assina e o registro profissional
de cada um; nunca inventar número de registro.

CARGO varia por disciplina ("Engenheiro eletricista" em elétrica/SPDA); ajustar se o
estudo for de outra disciplina.

## Códigos de documento

Padrão: `<SIGLA>-AAAAMM-NNN` (ex.: `ABC-202604-002`), com a sigla da empresa.
Se a empresa já tem convenção própria, usar a dela — confirmar com o operador. Em séries (Parte 1 / Parte 2), citar o documento
relacionado pelo código na capa, em nota e no encerramento (cross-reference em 3
lugares).

## Rodapé e identidade

Tudo vem da marca, nunca do gerador: nome da empresa (`empresa`), contato do rodapé
(`contato.email`, ou `contato.site` se não houver e-mail), tagline da capa (`descricao`)
e logo (`logo.sobre_escuro`). Logo de parceria, quando houver, entra por
`logo_parceiro_src` no `meta.yaml` da obra.

## Disclaimers obrigatórios

Sempre incluir, na seção de Limitações:
- O relatório NÃO substitui projeto elétrico executivo com ART.
- Estimativas de demanda são preliminares, sujeitas a validação por medição.
- Custos são referenciais (citar base, ex.: SINAPI/mercado da data) — sujeitos a
  cotação formal.
- Quando aplicável: dados obtidos por vistoria visual; valores de entrada a
  confirmar junto à concessionária / projeto original.
