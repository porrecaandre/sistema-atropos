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
  - `locais[].dias`: dias de uma subseção; `locais[].fer`: feriados fixos por lei (mês, dia); `mov`: feriados municipais móveis (["cc", nome] = Corpus Christi; ["asc", nome] = Ascensão; ["scj", nome] = Sagrado Coração de Jesus; ["penha", nome] = N. Sra. da Penha, segunda-feira após a oitava da Páscoa), aplicados todo ano; `conf`: feriados a confirmar (não aplicados); `provaveis`: datas prováveis do ano seguinte; `pendente`: true ou texto, enquanto os feriados municipais não estiverem confirmados.
  - Cada dia: `{"n": "descrição (ato)"}` = sem expediente; `"red": true` = expediente reduzido ou indisponibilidade do sistema (CPC, art. 224, §1º: o prazo não começa nem termina nesse dia); `"susp": true` = prazos suspensos (dia não contado, inclusive no penal); `"util": true` = dia com expediente apesar de feriado legal (ex.: feriado antecipado por portaria).
  - `avisos`: `{"texto", "desde", "ate", "ufs", "locais", "trf"}` (todos opcionais, exceto `texto`).
  - `atualizado_em`: data da última alteração de conteúdo; `verificado_em`: data da última verificação.

## Frequência

Três execuções por dia (horário de Manaus): início da manhã, perto do almoço e fim da tarde. Cada execução faz o roteiro completo, inclusive a busca de notícias e portarias recentes, porque suspensões e indisponibilidades costumam sair a qualquer hora.

## Fontes que funcionaram (dezembro de 2026)

- TRF4: calendário oficial por órgão em `trf4.jus.br/trf4/controlador.php?acao=calendario_feriados_listar&selOrgao=N` (1 = TRF4, 2 = JFRS, 3 = JFSC, 4 = JFPR), com feriados municipais de cada subseção.
- TRF3: pasta `trf3.jus.br/documentos/seju/Feriados/<ano>/` (portaria CATRF3R anual e calendário em PDF).
- TRF2: páginas "prazos suspensos e feriados" da JFRJ e da JFES e as portarias PRES/TRF2 anuais (844 para o RJ, 845 para o ES em 2026).
- TRF5: atos da Presidência em `www4.trf5.jus.br/comunicacao-social/anexo/<n>`; JFPB publica a portaria anual em `sistemas.jfpb.jus.br/media/`.
- TRF1: portarias Diref de cada seção em `trf1.jus.br/sj<uf>/conteudo/`. Arquivos com espaço no nome costumam ser bloqueados; procurar outra cópia.
- TREs: portarias de feriados reproduzidas no `sintse.tse.jus.br` (DJE dos TREs). Os sites dos TREs muitas vezes chegam vazios ao WebFetch.
- Listas do MPF (portarias das PRs) servem só como indício: os feriados ficam em `conf` (não aplicados) até a confirmação da Justiça.

## Roteiro de cada execução

1. Verificar novidades das últimas 72 horas (notícias dos sites dos tribunais e portarias) e as portarias do ano corrente e do seguinte:
   - CNJ: suspensões nacionais de prazos.
   - Cada TRF (1ª a 6ª Região): notícias e portarias sobre feriados, pontos facultativos, suspensão de expediente ou de prazos e indisponibilidade do PJe/eproc; portaria anual de feriados do ano seguinte (normalmente publicada entre agosto e janeiro).
   - Seções Judiciárias: portarias de feriados municipais e suspensões locais.
   - TSE e TREs: portarias anuais de feriados e expediente de cada TRE, suspensões de prazos, indisponibilidade do PJe eleitoral e o calendário eleitoral (início e fim do período eleitoral da próxima eleição).
   - Suspensões que valem só para processos de uma das partes (ex.: feitos com o INSS, a AGU ou a DPU) não entram no cálculo geral: registrar como aviso, com a parte e as datas.
2. Ano seguinte: assim que sair a portaria anual de um tribunal ou seção, lançar as datas em `dias`, apagar os `provaveis` daquele ano e retirar `pendente_ano`, sem esperar aprovação. Não registrar avisos sobre eventos esportivos ou datas já passadas.
3. Completar a base aos poucos: escolher até 10 locais com `pendente` (alternar entre subseções da Justiça Federal e TREs) (priorizar capitais) e buscar a portaria oficial de feriados locais da respectiva Seção Judiciária. Confirmados, lançar os fixos em `fer`, os móveis em `mov` e os do ano em `dias`, e retirar `pendente`. Lista oficial antiga (de anos anteriores) pode ser aplicada, mas o `pendente` passa a ser um texto que cite o ato e peça conferência. Conferir também se a lista de subseções da região está completa e correta.
4. Rodar `python3 ferramentas/montar.py` (valida os dados e atualiza o índice e a cópia offline).
5. Atualizar `verificado_em` de todas as regiões; `atualizado_em` só das que mudaram.
6. Commit em `main` com mensagem que liste as mudanças e as fontes, e `git push`.
7. Apagar avisos vencidos (`ate` anterior a hoje menos 60 dias).
