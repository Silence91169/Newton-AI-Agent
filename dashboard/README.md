# Newton AI Agent service status

From this directory run `npm ci` and `npm run dev`. The page checks the FastAPI service at `http://localhost:8000/health`. To use another server set `VITE_API_URL` in `.env.local` and restart Vite. Only use a public API origin here. All keys belong in the backend environment.

The backend reports HTTP 503 on health and solve requests until the three required server settings are present. HTTP 200 confirms the API has loaded its configuration. It does not test external database or provider connectivity.
