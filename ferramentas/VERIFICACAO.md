# Verificação diária da base de dados

Roteiro seguido pela tarefa agendada que mantém `dados/` atualizado. A publicação é automática, sem aprovação prévia (decisão do idealizador, 04/12/2026).

## Princípios

1. Só fontes oficiais: sites dos TRFs, do TSE e dos TREs, das Seções Judiciárias (trf1.jus.br/sjXX, jfsp.jus.br, jfrj, jfes, jfpr, jfsc, jfrs, jfce, jfrn, jfpb, jfpe, jfal, jfse etc.), diários eletrônicos da Justiça Federal, CNJ (atos.cnj.jus.br), CJF e Planalto. Nunca blogs, sites de advocacia ou calculadoras de terceiros.
2. Nunca inventar feriado. Cada data aplicada leva no texto o ato de origem (ex.: "Portaria Presi TRF1 5/2026").
3. Na dúvida, não alterar o cálculo: registrar um aviso (`avisos`) para o usuário conferir. Não aplicar uma data é o critério mais seguro (o prazo termina antes, nunca depois).
4. Datas de portaria anual valem só para o ano. Para o ano seguinte, ficam como `provaveis` até a nova portaria.
5. Suspensões por instabilidade costumam ser publicadas depois do fato. Incluí-las assim que publicadas, com a data do fato.

## Modelo dos dados

- `dados/nacional.json`: dias que valem para todo o país (ex.: suspensão de prazos pelo CNJ). O `montar.py` copia para cada região.
- `dados/eleitoral.json`: os 27 TREs (um local por TRE, `trf` = "TRE-UF"), com `periodos` eleitorais (`inicio`, `fim`, `fonte`). O `fim` é a data limite da diplomação fixada no calendário eleitoral; enquanto não fixada, `null`.
- `dados/trf.json`: gerado pelo `montar.py` a partir das regiões (sede de cada TRF). Não editar à mão.
- `dados/<regiao>.json`:
  - `tribunais.TRFx.dias`: dias do tribunal (toda a região).
  - `secoes.UF.dias`: dias da Seção Judiciária (todo o estado).
  - `locais[].dias`: dias de uma subseção; `locais[].fer`: feriados fixos por lei (mês, dia); `conf`: feriados a confirmar (não aplicados); `provaveis`: datas prováveis do ano seguinte; `pendente`: true ou texto, enquanto os feriados municipais não estiverem confirmados.
  - Cada dia: `{"n": "descrição (ato)"}` = sem expediente; `"red": true` = expediente reduzido ou indisponibilidade do sistema (CPC, art. 224, §1º: o prazo não começa nem termina nesse dia); `"susp": true` = prazos suspensos (dia não contado, inclusive no penal); `"util": true` = dia com expediente apesar de feriado legal (ex.: feriado antecipado por portaria).
  - `avisos`: `{"texto", "desde", "ate", "ufs", "locais", "trf"}` (todos opcionais, exceto `texto`).
  - `atualizado_em`: data da última alteração de conteúdo; `verificado_em`: data da última verificação.

## Roteiro de cada execução

1. Verificar novidades das últimas 72 horas e as portarias do ano corrente e do seguinte:
   - CNJ: suspensões nacionais de prazos.
   - Cada TRF (1ª a 6ª Região): portarias sobre feriados, pontos facultativos, suspensão de expediente ou de prazos e indisponibilidade do PJe/eproc; portaria anual de feriados do ano seguinte (normalmente publicada em dezembro ou janeiro).
   - Seções Judiciárias: portarias de feriados municipais e suspensões locais.
   - TSE e TREs: portarias anuais de feriados e expediente de cada TRE, suspensões de prazos, indisponibilidade do PJe eleitoral e o calendário eleitoral (início e fim do período eleitoral da próxima eleição).
2. Completar a base aos poucos: escolher até 10 locais com `pendente` (alternar entre subseções da Justiça Federal e TREs) (priorizar capitais) e buscar a portaria oficial de feriados locais da respectiva Seção Judiciária. Confirmados, mover para `dias` (ano corrente) e `provaveis` (ano seguinte) e retirar `pendente`. Conferir também se a lista de subseções da região está completa e correta.
3. Rodar `python3 ferramentas/montar.py` (valida os dados e atualiza o índice e a cópia offline).
4. Atualizar `verificado_em` de todas as regiões; `atualizado_em` só das que mudaram.
5. Commit em `main` com mensagem que liste as mudanças e as fontes, e `git push`.
6. Apagar avisos vencidos (`ate` anterior a hoje menos 60 dias).
