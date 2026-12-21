# Revisão, pelo autor, da triagem proposta por IA

## Por que esta revisão existe

A classificação de cada registro pelos critérios (etapas T1 a T3) foi **proposta por um sistema de IA** (Claude, Anthropic) e registrada em `data/screening_decisions.csv`.

A Portaria CAPES nº 494/2026 (art. 3º, parágrafo único) proíbe que uma decisão de avaliação seja tomada **exclusivamente** por um sistema de IA. O art. 31 exige que todo conteúdo produzido com auxílio de IA seja verificado e validado pelo usuário. Este protocolo registra essa verificação.

## O que é revisto

A planilha é gerada por `python src/amostra_revisao.py`, com semente fixa (20261221). Rodar o script de novo gera exatamente a mesma planilha.

| Bloco | Registros | O que o autor responde |
|---|---|---|
| A | **Todos** os 86 que passaram na T2: 28 incluídos, 55 com CE5, 2 com CE10 e 1 aguardando | O registro atende de fato a CI1, CI2 e CI3? Se não, qual CE se aplica? |
| B | Amostra estratificada dos 380 excluídos na T2: 20% de cada critério, no mínimo 8, ou todos quando o critério tem menos de 10 registros. São 86 registros: CE1 21, CE2 21, CE3 19, CE4 8, CE9 8, CE8 6, CE7 2, CE11 1 | O critério de exclusão proposto está certo? |
| C | Amostra de 20 das 337 duplicatas (CE6) | É mesmo o mesmo trabalho que aparece numa base anterior? |

**Regra de ampliação.** Se o autor discordar de mais de 1 em cada 10 registros de um critério do Bloco B, ele revê **todos** os registros desse critério, e não só a amostra.

## Como preencher

1. Abra `data/revisao_triagem.xlsx`. A coluna `link` leva ao resumo. Para Semantic Scholar, Scopus, SciELO e SBC, o link é uma busca pelo título.
2. Na coluna amarela `decisao_autor`, escolha uma opção da lista:
   - **Bloco A:** `ELEGIVEL`, ou o código CE.
   - **Bloco B:** o código que você aplicaria (repetir o código proposto significa que concorda), ou `ELEGIVEL`.
   - **Bloco C:** `DUPLICATA_OK` ou `NAO_E_DUPLICATA`.
   - Em qualquer bloco: `INCERTO`, quando o resumo não basta.
3. Preencha `justificativa_autor` sempre que discordar ou marcar `INCERTO`, e `data_revisao` em todas as linhas.
4. Salve a planilha e faça o commit dela. A planilha preenchida é o registro da revisão.

Ritmo sugerido: de 40 a 50 registros por dia, em quatro sessões. Comece pelo Bloco A, que é o que mais pesa no resultado.

## Depois da revisão

- Onde você discordou, a decisão em `data/screening_decisions.csv` passa a ser a sua. Rode `python src/prisma_counts.py` para atualizar os números e o fluxograma.
- Registre aqui o resultado: a concordância por bloco e por critério, quantas decisões mudaram e se algum critério foi revisto por inteiro.
- O texto da tese (Seção 3.1) passa a descrever a triagem como "proposta por IA e revisada pelo autor: integralmente nos registros que passaram por título e resumo e por amostra estratificada nos excluídos", com a concordância encontrada.

## Resultado

*A preencher depois da revisão.*

| Bloco | Revistos | Concordância | Decisões alteradas |
|---|---|---|---|
| A | | | |
| B | | | |
| C | | | |
