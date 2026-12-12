# RecruitFlow

Simule a seleção para uma vaga de implantação de ERP. O quadro acompanha as candidaturas de hoje e o funil mostra quantas já passaram por cada etapa. Experimente agendar duas entrevistas no mesmo horário, reagendar uma delas e conferir os avisos entregues pelo worker.

![Quadro de seleção e indicadores](docs/tela.png)

## Iniciar

Requer Docker Desktop com Compose v2. Faça o primeiro build com acesso ao registro de pacotes. Na pasta do repositório:

~~~powershell
docker compose build web
docker compose up -d --wait
docker compose exec -T web python manage.py carregar_demo
docker compose exec -T web python manage.py reprocessar_avisos
docker compose exec -T web python -m pytest -q
~~~

Abra **http://localhost:8122**. Os acessos são só para a demonstração local. A carga inicial também ocorre ao iniciar o serviço web e preserva alterações ao ser repetida.

| Acesso | Senha fictícia | Função |
|---|---|---|
| rh | local-rh | Gerenciar vagas e candidaturas, registrar transições e reuniões |
| leo | local-leo | Consultar as próprias entrevistas e registrar observações |

## Demonstração

1. Em V-22, confira o funil de 15/04/2026. As cinco inscrições passaram por **4 triagens, 3 entradas em entrevista, 2 propostas e 1 contratação**. A desistência permanece consultável. Apenas duas reuniões já ocorreram.
2. Abra C05. Mova a candidatura para Triagem e depois para Entrevista, justificando cada mudança. O relógio da vaga V-22 fica em 15/04/2026. Vagas novas usam a data corrente.
3. Marque entrevista com Léo em 16/04/2026 das 09h30 às 10h em Fortaleza. C03 já ocupa das 09h às 10h. A operação deve ser recusada. Repita das 10h às 10h30 e confira o lembrete no cartão.
4. Em outra sessão, entre como leo e abra a entrevista. Ao registrar feedback da reunião realizada, as entradas anteriores continuam no histórico.

![Movimento da candidatura e resolução do conflito](docs/demo.gif)

## Arquitetura

~~~mermaid
flowchart LR
    Navegador --> Django
    Django --> PostgreSQL
    Django --> Redis
    Redis --> Celery
    Celery --> PostgreSQL
~~~

Os [dados fictícios](dados/exemplo/processo.json) usam datas locais de abril. As [regras](vagas/servicos.py) armazenam horários no PostgreSQL, conferem versões dos cartões e serializam agendamentos concorrentes por entrevistador e pessoa. Intervalos adjacentes são válidos. A fila mantém uma linha de aviso por reunião, versão e tipo. O worker [entrega os avisos](vagas/tasks.py) na caixa local, sem enviar mensagens. Após uma indisponibilidade do Redis, o comando `reprocessar_avisos` reenfileira as pendências.

O corte do painel inclui o último dia selecionado. Conversão de inscrição é contratações ÷ inscrições, ou 20%. A taxa de proposta é propostas ÷ entradas em entrevista, ou 66,67%. O tempo médio considera só contratações concluídas, oito dias no cenário inicial. O quadro atual inclui movimentos posteriores ao corte.

Os testes usam outro banco e verificam acesso por papel, transição inválida, duas reservas simultâneas e entregas repetidas. O laboratório usa o servidor Django local e acessos de exemplo. Encerre com `docker compose down`. Para reproduzir o cenário original após editar os cartões, use outro nome de projeto Compose com `$env:COMPOSE_PROJECT_NAME = "recruitflow-segunda-demo"` antes da inicialização, com a porta liberada.
