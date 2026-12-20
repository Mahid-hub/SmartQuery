# SmartQuery

The React frontend sends queries to the FastAPI backend. The backend looks for a saved answer in Qdrant and calls Groq when it needs a new answer.

## Run locally

From the project root, install and start the backend in PowerShell.

```powershell
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
python -m uvicorn backend.api:app --reload
```

Set `QDRANT_URL`, `QDRANT_API_KEY`, and `GROQ_API_KEY` in the root `.env` file or the backend environment.

In a second terminal, start the frontend.

```powershell
cd frontend
npm install
npm run dev
```

## Deployment

Railway can use `backend` as its root directory, `pip install -r requirements.txt` as its build command, and `uvicorn api:app --host 0.0.0.0 --port $PORT` as its start command.

Set `FRONTEND_ORIGINS` on Railway to the frontend URL. Set `VITE_API_BASE_URL` on Netlify to the Railway URL before building the frontend. Netlify uses `netlify.toml` for the build settings.
