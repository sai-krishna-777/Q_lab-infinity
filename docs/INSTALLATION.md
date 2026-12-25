# Installation and deployment

## Requirements

- Python 3.10 or newer
- Node.js 22.12+ or 24+ (with npm), to develop or build. Not needed to run the prebuilt ZIP
- Internet access for the first dependency install

Backend tests were run on Python 3.10 and 3.13 (Linux). Windows packages resolve for
Python 3.10 – 3.14, but the app has not been run on Windows.

## Run for development (two terminals)

Terminal 1, backend:

```bash
cd backend
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Terminal 2, frontend:

```bash
cd frontend
npm ci
npm run dev
```

Open <http://localhost:5173>. The dev server forwards `/api` to the backend.
Most labs also work with the frontend alone.

## Run the production build

```bash
cd frontend && npm ci && npm run build
cd ../backend && uvicorn app.main:app --port 8000
```

FastAPI serves `frontend/dist` and the API together on <http://localhost:8000>.
`start.sh` / `start.bat` in the project root start the server, using an existing build.
Pass `build` to rebuild it first.

## Test on an Android phone (same Wi-Fi)

1. Run `start.bat lan` (Windows) or `./start.sh lan`.
   In development mode use `npm run dev -- --host` with the backend running.
2. Find the laptop's IP address (`ipconfig` on Windows, `ip addr` or `ifconfig` elsewhere).
3. On the phone open `http://<laptop-ip>:8000` (or `:5173` in development).
4. If it does not load, allow Python or Node through the laptop's firewall for private networks.

Use this only on a network you trust: there is no login. Copy buttons may be blocked by the
browser on plain `http://` addresses; select the text or use Download instead.

## Environment variables

| Variable | Used by | Default | Purpose |
| --- | --- | --- | --- |
| `ALLOWED_ORIGINS` | backend | local dev origins | CORS origins, comma separated (only for a separately hosted frontend) |
| `DATABASE_PATH` | backend | `data/qlab.db` | SQLite file for the notebook |
| `FRONTEND_DIST` | backend | `../frontend/dist` | Built frontend to serve |
| `VITE_API_URL` | frontend build | empty (same origin) | API address when hosted separately |

Relative paths are resolved from `backend/`. The backend reads real environment variables;
it does not load `.env` files itself. Vite does read `frontend/.env`.
No secrets are needed. Never commit any.

## Put the project on GitHub

```bash
git init
git add .
git commit -m "Q-LAB INFINITY"
git branch -M main
git remote add origin https://github.com/<you>/q-lab-infinity.git
git push -u origin main
```

## Deploy on Render

**One service (recommended).** In the Render dashboard choose New → Blueprint, select the
repository and apply `render.yaml`. The build installs Python packages, builds the React app,
and FastAPI serves both.

**Two services.** Choose `render.split.yaml` as the Blueprint path. When prompted for
`ALLOWED_ORIGINS`, enter the static site's URL. If Render gives a service a different
hostname than expected, correct `ALLOWED_ORIGINS` afterwards and redeploy.

Manual settings for one service:

| Setting | Value |
| --- | --- |
| Runtime | Python |
| Build command | `pip install -r backend/requirements.txt && cd frontend && npm ci --include=dev && npm run build` |
| Start command | `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Health check path | `/api/health` |
| Environment | `PYTHON_VERSION=3.13.5`, `NODE_VERSION=22.24.0` |

Notes:

- These Blueprint files follow Render's published format but **have not been deployed from this
  project**, so check the first build log. If it reports an unsupported Node version, use the
  two-service Blueprint.
- On the free plan the service sleeps when idle (the first request is slow) and the disk is
  temporary, so the SQLite notebook is reset on restarts.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| "The Q-LAB backend is not reachable" | Start the backend; browser simulation still works without it |
| `npm ci` or `npm test` rejects the Node version | Install Node 22.12+ or 24+ |
| Qiskit fails to install | Use Python 3.12 or 3.13 (64-bit) |
| Windows: "Python was not found" | Install from python.org; the Microsoft Store shortcut is not enough |
| Changes to the code do not appear | Run `start.bat build` / `./start.sh build` |
| Port 8000 is busy | Stop the other program, or pass `--port` to uvicorn (development proxy: edit `frontend/vite.config.ts`) |
