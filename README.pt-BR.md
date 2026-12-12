# RecruitFlow

[![Read in English](docs/readme-en.svg)](README.md)

Acompanhe uma vaga de analista de implantação de ERP da inscrição até a contratação. O quadro em Django mostra o estado atual das candidaturas. O funil conta quantas candidaturas distintas passaram por cada etapa até a data escolhida. Experimente os dois recursos ao marcar uma entrevista em horário ocupado e em seguida em um intervalo livre.

![Quadro de candidaturas e funil acumulado da vaga de exemplo V-22](docs/tela.png)

## Iniciar o laboratório local

Use Docker Desktop e Compose v2. Na raiz do repositório, execute os comandos pelo PowerShell. O primeiro build baixa imagens e pacotes Python. O Django aplica as migrações e carrega o [processo fictício](dados/exemplo/processo.json) na inicialização. Repetir `carregar_demo` preserva alterações na V-22.

~~~powershell
docker compose build web
docker compose up -d --wait
docker compose exec -T web python manage.py carregar_demo
docker compose exec -T web python manage.py reprocessar_avisos
docker compose exec -T web python -m pytest -q
~~~

Abra o [RecruitFlow](http://127.0.0.1:8122) com uma das contas fictícias locais. Use sessões separadas do navegador para comparar os dois perfis.

| Usuário | Senha de teste | Permissões |
|---|---|---|
| `rh` | `local-rh` | Gerenciar vagas, candidaturas, mudanças de etapa e entrevistas |
| `leo` | `local-leo` | Consultar entrevistas atribuídas e registrar avaliações |

## Reproduzir um conflito de agenda

1. Entre como `rh`. Confira o relatório da V-22 em **15/04/2026** antes de editar. A vaga V-22 usa um relógio fixo para a demonstração. Vagas novas usam o horário atual.
2. Abra **C05 · Eli Exemplo**. Selecione **Triagem**, informe a **Justificativa** e clique em **Mover para etapa**. Repita para **Entrevista**. O formulário de agendamento será exibido.
3. Escolha Léo em **16/04, das 09h30 às 10h**, no horário de Fortaleza. C03 já ocupa o período das 09h às 10h. Espere a mensagem “Conflito de agenda”. Tente **das 10h às 10h30**. A entrevista será aceita. Recarregue o cartão para ver o estado do lembrete.
4. Entre como `leo` e veja a agenda. Abra uma entrevista já realizada e selecione **Registrar feedback**. Salvar acrescenta uma entrada ao histórico e marca a reunião como realizada.

![Mudança de etapa, tentativa em horário ocupado e agendamento no horário seguinte](docs/demo.gif)

### Interpretar o funil inicial

| Indicador | Como conferir |
|---|---|
| Contagem por etapa | 5 inscrições → 4 triagens → 3 entradas em entrevista → 2 propostas → 1 contratação |
| Entrevistas realizadas | 2 reuniões. C03 já entrou na etapa de entrevista e ainda está com a reunião agendada. |
| Conversão em contratação | 1 ÷ 5 = 20% |
| Taxa de proposta | 2 ÷ 3 ≈ 66,67% |
| Prazo médio até a contratação | 8 dias da inscrição à contratação de C01. Só entram no cálculo as contratações concluídas. |

O relatório inclui o dia selecionado inteiro. C04 desistiu após a triagem e continua contando nas duas primeiras etapas. Alterar o corte mantém o estado atual do quadro.

## Fluxo dos dados e recuperação

~~~mermaid
flowchart LR
    Navegador --> Django
    Django --> PostgreSQL
    Django --> Redis
    Redis --> Celery
    Celery --> PostgreSQL
~~~

A [camada de serviços](vagas/servicos.py) confere a versão do cartão e bloqueia os registros do entrevistador e da pessoa candidata em uma transação PostgreSQL. Há conflito quando cada intervalo começa antes de terminar o outro. Intervalos adjacentes são válidos. Remarcar incrementa a versão da reunião e substitui os lembretes anteriores.

Após o commit, o Redis recebe uma tarefa para o [Celery](vagas/tasks.py). A entrega atualiza um registro local, sem envio de mensagem externa. A combinação de reunião, versão e tipo de lembrete é única. Se o Redis ficar indisponível, repita `docker compose exec -T web python manage.py reprocessar_avisos` para reenfileirar as pendências.

## Testes e encerramento

Os [testes](tests/test_selecao.py) usam outro banco e verificam permissões, transições inválidas, reservas simultâneas e entregas repetidas. Este laboratório usa o servidor de desenvolvimento do Django e credenciais públicas de teste. Mantenha o acesso local.

Use `docker compose down` para parar os serviços e preservar o volume. Para começar com uma base nova, libere a porta 8122, defina `$env:COMPOSE_PROJECT_NAME = 'recruitflow-segunda-demo'` em uma nova sessão do PowerShell e repita os comandos de inicialização.

---

[**Desenvolvedor Christian Sousa**](https://christiansousa.dev)
