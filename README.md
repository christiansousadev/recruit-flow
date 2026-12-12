# RecruitFlow

[![Ler em português (PT-BR)](docs/readme-pt-br.svg)](README.pt-BR.md)

Follow an ERP implementation analyst vacancy from application to hire. The Django board shows where each application stands today. The funnel counts how many distinct applicants reached each stage by a chosen date. You can test both views by scheduling a conflicting interview and trying an adjacent time slot.

![Hiring board and cumulative funnel for the sample vacancy V-22](docs/tela.png)

## Start the local lab

Run these commands from the repository root in PowerShell with Docker Desktop and Compose v2. The first build downloads images and Python packages. Django applies migrations and loads the [example process](dados/exemplo/processo.json) on startup. Repeating `carregar_demo` preserves edits to V-22.

~~~powershell
docker compose build web
docker compose up -d --wait
docker compose exec -T web python manage.py carregar_demo
docker compose exec -T web python manage.py reprocessar_avisos
docker compose exec -T web python -m pytest -q
~~~

Open [RecruitFlow](http://127.0.0.1:8122) with one of the local test accounts. Use separate browser sessions to compare the two roles.

| Username | Demo password | Access |
|---|---|---|
| `rh` | `local-rh` | Manage vacancies, applications, stage changes and interviews |
| `leo` | `local-leo` | View assigned interviews and add feedback |

## Reproduce a scheduling conflict

1. Sign in as `rh`. Check the V-22 report for **April 15, 2026** before editing. V-22 uses a fixed demo clock. Newly created vacancies use the current time.
2. Open **C05 · Eli Exemplo**. Select **Triagem**, enter a reason in **Justificativa** and click **Mover para etapa**. Repeat for **Entrevista**. The booking form now appears.
3. Choose Léo for **April 16, 09:30–10:00**, Fortaleza time. C03 already occupies 09:00–10:00. Expect “Conflito de agenda”. Try **10:00–10:30** instead. The interview is accepted. Reload the card to see the reminder status.
4. Sign in as `leo` to view the agenda. Open a completed interview and select **Registrar feedback**. Saving adds an entry to the history and marks the meeting as completed.

![Moving an application, checking a conflicting time and booking the next slot](docs/demo.gif)

### Read the starting funnel

| Metric | How to verify it |
|---|---|
| Stage counts | 5 applications → 4 screenings → 3 interview stages → 2 offers → 1 hire |
| Completed interviews | 2 meetings. C03 has reached the interview stage and is still scheduled. |
| Hiring conversion | 1 ÷ 5 = 20% |
| Offer rate | 2 ÷ 3 ≈ 66.67% |
| Mean time to hire | 8 days from application to hire for C01. Only completed hires count. |

The report includes the entire selected day. C04 withdrew after screening and still contributes to those two stages. Changing the cutoff leaves the board's current state intact.

## Data flow and recovery

~~~mermaid
flowchart LR
    Browser --> Django
    Django --> PostgreSQL
    Django --> Redis
    Redis --> Celery
    Celery --> PostgreSQL
~~~

The [service layer](vagas/servicos.py) checks card versions and locks the interviewer and candidate rows in a PostgreSQL transaction. Two appointments conflict when each starts before the other ends. Adjacent intervals are valid. Rescheduling creates a new meeting version and replaces previous reminders.

After commit, Redis queues a task for [Celery](vagas/tasks.py). Delivery updates a local database record. No external message is sent. Each meeting, version and reminder type has a unique record. If Redis was unavailable, rerun `docker compose exec -T web python manage.py reprocessar_avisos` to retry pending reminders.

## Tests and shutdown

The [tests](tests/test_selecao.py) use a separate database and cover permissions, invalid stage changes, concurrent bookings and repeated deliveries. This lab uses Django’s development server and public demo credentials. Keep it local.

Run `docker compose down` to stop the services and retain the volume. To start again with fresh data, free port 8122, set `$env:COMPOSE_PROJECT_NAME = 'recruitflow-segunda-demo'` in a new PowerShell session and repeat the startup commands.

---

[**Developer Christian Sousa**](https://christiansousa.dev)
