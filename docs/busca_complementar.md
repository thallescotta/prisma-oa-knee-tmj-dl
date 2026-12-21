# Busca complementar (rascunho, v2.5)

**Situação:** rascunho, ainda não executado. Quando for rodar uma string, registre a data e o número de registros na tabela do fim. Só depois disso a string passa para `src/config.py`.

## Por que fazer uma busca complementar

Na revisão da metodologia, em 21/12/2026, apareceram termos que as strings B1 e B2 não cobrem:

| String | O que falta | Por que importa |
|---|---|---|
| B2 (PubMed) | `TMJ[tiab]` | Está no IEEE, na Europe PMC, no arXiv, no Semantic Scholar e no Scopus, mas não no PubMed |
| B2 | *osteoarthrosis* | É um termo comum na literatura da ATM ("TMJ osteoarthrosis"). Só a string S1 do SciELO tem "osteoartrose" |
| B2 | côndilo mandibular, *condylar resorption*, *bone changes* | Muitos estudos de TC de feixe cônico (CBCT) descrevem o achado degenerativo sem usar o termo "osteoarthritis" |
| B1 e B2 | *neural network\** em texto livre (PubMed), *transformer* e *artificial intelligence* | O PubMed só tinha "convolutional neural network\*" e os descritores MeSH. Estudos com *vision transformer* podem não usar "deep learning" no resumo |
| B1 | lesão ou degeneração da cartilagem, Kellgren, WORMS, MOAKS | O CI1 aceita "achado degenerativo", mas a B1 exige o termo osteoartrite |
| B1 | *MR imag\**, *grade\**, *severity* | Variações de escrita da RM e da tarefa de graduação |

Os novos termos para côndilo usam sempre "mandibular". Isso é proposital: só *condyl\** traria o côndilo femoral do joelho para a B2.

## Como rodar sem triar tudo de novo

Cada string abaixo tem duas formas:
- a **completa** (nova), que é a que fica registrada como a string final;
- o **delta**, que é a nova `NOT` a antiga e devolve só os registros que a busca original não encontrou. Só o delta precisa ser triado.

Os registros do delta entram em `data/screening_decisions.csv` com `string = B1c` ou `B2c`. Depois disso, a deduplicação (CE6) contra as outras bases continua normal.

## PubMed

**B1c (completa)**

```
("Osteoarthritis, Knee"[MeSH] OR "knee osteoarthritis"[tiab] OR (knee[tiab] AND (osteoarthritis[tiab] OR "cartilage degeneration"[tiab] OR "cartilage lesion*"[tiab] OR "cartilage defect*"[tiab] OR Kellgren[tiab] OR WORMS[tiab] OR MOAKS[tiab])))
AND ("Magnetic Resonance Imaging"[MeSH] OR MRI[tiab] OR "magnetic resonance"[tiab] OR "MR imag*"[tiab])
AND ("Deep Learning"[MeSH] OR "Neural Networks, Computer"[MeSH] OR "deep learning"[tiab] OR "neural network*"[tiab] OR transformer*[tiab] OR "artificial intelligence"[tiab])
AND (classif*[tiab] OR grading[tiab] OR grade*[tiab] OR severity[tiab] OR diagnos*[tiab] OR detect*[tiab])
AND 2021:2026[dp]
```

**B2c (completa)**

```
("Temporomandibular Joint"[MeSH] OR "Temporomandibular Joint Disorders"[MeSH] OR "Mandibular Condyle"[MeSH] OR temporomandibular[tiab] OR TMJ[tiab] OR "mandibular condyl*"[tiab])
AND ("Osteoarthritis"[MeSH] OR osteoarthritis[tiab] OR osteoarthrosis[tiab] OR "degenerative joint disease"[tiab] OR "degenerative bone"[tiab] OR "bone changes"[tiab] OR "condylar resorption"[tiab])
AND ("Deep Learning"[MeSH] OR "Neural Networks, Computer"[MeSH] OR "deep learning"[tiab] OR "neural network*"[tiab] OR transformer*[tiab] OR "artificial intelligence"[tiab])
AND 2021:2026[dp]
```

**Delta.** No PubMed, faça a busca original (B1 ou B2 de `src/config.py`, com o filtro de ano) e a nova. Depois combine as duas em *Advanced → History*: `#nova NOT #antiga`.

## Scopus (Portal CAPES)

O Scopus B2 precisa ser rodado de novo de qualquer forma, porque o zero de 22/11/2026 é implausível. Rode já a versão nova, e rode também a B2 original para registrar o número dela.

**B2c**

```
TITLE-ABS-KEY((temporomandibular OR tmj OR "mandibular condyl*") AND (osteoarthritis OR osteoarthrosis OR "degenerative joint disease" OR "degenerative bone" OR "bone changes" OR "condylar resorption") AND ("deep learning" OR "neural network*" OR transformer* OR "artificial intelligence")) AND PUBYEAR > 2020 AND PUBYEAR < 2027
```

**Delta da B1c** (só os registros que a B1 de 22/11 não trouxe)

```
TITLE-ABS-KEY((("knee osteoarthritis" OR (knee AND (osteoarthritis OR "cartilage degeneration" OR "cartilage lesion*" OR "cartilage defect*" OR kellgren OR worms OR moaks))) AND (mri OR "magnetic resonance" OR "MR imag*") AND ("deep learning" OR "neural network*" OR transformer* OR "artificial intelligence") AND (classif* OR grading OR grade* OR severity OR diagnos* OR detect*))) AND NOT TITLE-ABS-KEY(("knee osteoarthritis" OR (knee AND osteoarthritis)) AND (mri OR "magnetic resonance") AND ("deep learning" OR "convolutional neural network*" OR "neural network*") AND (classif* OR grading OR diagnos* OR detection)) AND PUBYEAR > 2020 AND PUBYEAR < 2027
```

Exporte em CSV **com resumo** (*Export → CSV → Abstract*). Na B1 de 22/11 a lista impressa veio sem resumo e a triagem foi feita só pelo título, diferente das outras bases.

## Web of Science (Portal CAPES, aba *Query Builder*)

```
B1c: TS=(("knee osteoarthritis" OR (knee AND (osteoarthritis OR "cartilage degeneration" OR "cartilage lesion*" OR "cartilage defect*" OR Kellgren OR WORMS OR MOAKS))) AND (MRI OR "magnetic resonance" OR "MR imag*") AND ("deep learning" OR "neural network*" OR transformer* OR "artificial intelligence") AND (classif* OR grading OR grade* OR severity OR diagnos* OR detect*)) AND PY=(2021-2026)
B2c: TS=((temporomandibular OR TMJ OR "mandibular condyl*") AND (osteoarthritis OR osteoarthrosis OR "degenerative joint disease" OR "degenerative bone" OR "bone changes" OR "condylar resorption") AND ("deep learning" OR "neural network*" OR transformer* OR "artificial intelligence")) AND PY=(2021-2026)
```

O Web of Science nunca foi executado com validade, então aqui não há delta: rode as duas strings completas.

## Registro de execução

| Data | Base | String | Registros | Observação |
|---|---|---|---|---|
| | PubMed | B1 original | | |
| | PubMed | B1c | | |
| | PubMed | B1c NOT B1 (delta) | | |
| | PubMed | B2 original | | |
| | PubMed | B2c | | |
| | PubMed | B2c NOT B2 (delta) | | |
| | Scopus | B2 original (rodar de novo) | | |
| | Scopus | B2c | | |
| | Scopus | delta da B1c | | |
| | Web of Science | B1c | | |
| | Web of Science | B2c | | |

Se o delta trouxer muitos registros (acima de uns 150), aperte o termo `"artificial intelligence"` ou o `"bone changes"`, que são os mais amplos, e registre aqui a mudança e o motivo.
