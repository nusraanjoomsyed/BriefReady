# BriefReady

AI review of client project requests. Team NexMinds.

Frontend (React) → backend (Flask) → AI module (Groq) → database (SQLite)

- `frontend/`  user interface
- `backend/`   API; `backend/web/` connects the frontend to it
- `AI_Module/` analysis and brief generation
- `database/`  SQLite storage
- `docs/`      built site for GitHub Pages

## Put it online

### 1. Upload to GitHub
Create a **public** repository, then run in this folder:

    git init
    git add .
    git commit -m "BriefReady"
    git branch -M main
    git remote add origin https://github.com/YOUR-NAME/YOUR-REPO.git
    git push -u origin main

### 2. Start the backend on Render (free)
1. Sign in at https://render.com with GitHub.
2. New → Blueprint → choose this repository.
3. Enter `GROQ_API_KEY` (from https://console.groq.com/keys).
4. Enter `FRONTEND_ORIGIN` as `https://YOUR-NAME.github.io`.
5. Apply, wait until it is Live, and copy its address.

Check: `ADDRESS/api/health` shows `{"status":"ok"}`.

### 3. Connect GitHub Pages to it
Edit `docs/config.js` on GitHub and paste the address:

    window.BRIEFREADY_API = 'https://briefready-xxxx.onrender.com'

### 4. Turn on Pages
Repository → Settings → Pages → Deploy from a branch → `main`, folder `/docs` → Save.

Your link: `https://YOUR-NAME.github.io/YOUR-REPO/`

## Run on your computer

    cd backend
    python -m venv venv
    venv\Scripts\python -m pip install -r requirements.txt
    copy ..\AI_Module\.env.example ..\AI_Module\.env     (then put your key in it)
    venv\Scripts\python app.py

Open http://localhost:5000

## After changing frontend code

    cd frontend
    npm install
    node ../backend/web/build.mjs

Commit the updated `docs/` and `backend/web/dist/`.

## Limits of the free setup
- The server sleeps after 15 idle minutes; the next request takes about a minute.
- The server database is erased on every restart or redeploy. Projects stay in each visitor's browser.
- Anyone with the link can use your Groq quota (capped at 200 analyses per day).
- There are no user accounts. Do not enter confidential client information.
