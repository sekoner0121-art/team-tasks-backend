# Team Tasks Backend

Backend for remote team task tracking: assigned tasks, progress percentages, contract and payment milestones.

## Features
- Tasks per team member with progress 0–100 and automatic status
- Contract and payment milestones with due dates
- REST API, JSON, optional bearer-token authentication
- SQLite storage, zero external dependencies (Python standard library)
- Unit tests included

## Run
```bash
API_TOKEN=change-me PORT=8000 python3 -m app.server
```

## API
- `GET /health`
- `GET /tasks` · `POST /tasks` `{"title":"...","assignee":"..."}`
- `POST /tasks/{id}/progress` `{"progress":70}`
- `GET /milestones` · `POST /milestones` `{"kind":"payment","title":"...","due":"2026-12-28"}`

## Tests
```bash
python3 -m unittest discover -s tests
```

## Favores MVP
Favores — pide una tarea, alguien la hace: clients post jobs, workers accept, progress is tracked, payment is held in escrow and released on completion with a 10% platform commission.
- `POST /users` · `GET/POST /jobs` · `POST /jobs/{id}/accept|progress|complete|rate` · `GET /wallet/{user_id}`
- Web UI: `web/marketplace.html`

## Security
Never commit tokens or personal data. Set `API_TOKEN` in the environment. See SECURITY.md.

## Author
Hugo Sánchez — remote freelance, Aguascalientes, Mexico. Contact through GitHub only.

## Payments and hosting
- Mercado Pago Checkout: set `MP_ACCESS_TOKEN` in the environment (never in code). `app/payments.py` creates checkout preferences in MXN.
- Hosting: `render.yaml` included for one-click deploy on Render; set `API_TOKEN` and `MP_ACCESS_TOKEN` as secret env vars.
- Web UI: `docs/index.html` for GitHub Pages.
