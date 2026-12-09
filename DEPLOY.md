# BrocAi Deployment Guide (Free Web Hosting Ready)

## Option 1 — All-in-One Free Domain on Render (`https://<your-app>.onrender.com`)
Your project includes a 2-stage [Dockerfile](./Dockerfile) and [render.yaml](./render.yaml) so **one free Web Service** serves both the **Ionic Angular frontend** and **Django REST API** under one free HTTPS domain:
1. Push the `BroCai` folder to a free GitHub repository.
2. Sign up for a free account at **render.com**, click **New → Blueprint** (or **New → Web Service** using Docker), and connect your GitHub repo.
3. Render automatically builds `frontend/www`, runs migrations, and launches your app at `https://brocai-matrimony.onrender.com` (free subdomain).
4. Visit `/admin-panel` and change the default admin password (`admin@brocai.app`).

> **Note on free-tier persistence:** Render's free disk resets on redeploys; for permanent production data/photos, attach a free Postgres database (Neon / Supabase) and cloud image storage later, or deploy the backend on PythonAnywhere free tier.

---

## Option 2 — Ultra-Fast Free Frontend Domain on Netlify (`https://<your-app>.netlify.app`)
Your built frontend bundle is in `frontend/www/` and configured via [netlify.toml](./netlify.toml):
1. Deploy `backend/` on **Render** or **PythonAnywhere** (free Python/Django hosting).
2. Uncomment the `/api/*` and `/media/*` proxy lines inside [netlify.toml](./netlify.toml) and replace `<YOUR_BACKEND_URL>` with your live backend URL.
3. Deploy the site on **Netlify** (either via the **Netlify Antigravity plugin**, GitHub connect, or drag-and-drop `frontend/www` in Netlify Drop) to get a live `https://<name>.netlify.app` web domain.

---

## Local Development (One Command)
Run from `BroCai/`:
```powershell
.\start-brocai.ps1
```
- Frontend: `http://127.0.0.1:4200`
- Backend API: `http://127.0.0.1:8000/api/`
- Admin Control Center: `http://127.0.0.1:4200/admin-panel` (`admin@brocai.app` / `admin123` locally)
