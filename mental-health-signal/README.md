# Mental Health Signal

> **Note:** `data/students_synthetic.csv` and `backend/models/model.joblib` are SYNTHETIC demo files generated from the web app's distilled model, only so the API runs end-to-end. For real results, train on your own dataset and replace both.

Student mental health score predictor (educational ML project, not a clinical tool).

- `web/index.html` : full app (UI + offline model, no server needed)
- `backend/` : FastAPI service serving the real Random Forest pipeline
- `data/` : put your dataset here (`students.csv`, git-ignored)

## 0. Enable real login (Supabase, free)

1. supabase.com > New project. Then **SQL Editor** > paste `supabase/schema.sql` > Run (creates the `history` table with Row Level Security, so each user only sees their own rows).
2. **Project Settings > API**: copy the *Project URL* and the *anon public* key into `web/config.js`. (The anon key is public by design; never put the `service_role` key anywhere in this repo.)
3. **Authentication > URL Configuration**: set *Site URL* to your deployed page (e.g. `https://<username>.github.io/mental-health-signal/`) and add the same URL under *Redirect URLs*. Needed for the email confirmation and password-reset links.
4. Optional: **Authentication > Providers > Email** controls "Confirm email". Keep it on for production.
5. Commit and push. Until `config.js` is filled in, sign-in shows "not configured" and Guest mode still works.

Behaviour: signed-in users get their history stored in their account (works across devices); guests keep history in the browser only. Password reset email opens the page and asks for a new password.

## 1. Deploy the web app (free, 2 minutes)

**GitHub Pages:** push to GitHub, then Settings > Pages > Source: **GitHub Actions**. The included workflow publishes `web/`.

**Netlify / Vercel / Cloudflare Pages:** import the repo, publish directory `web`, no build command.

## 2. Run the API locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
python backend/train.py data/students_synthetic.csv  # or your real CSV; creates backend/models/model.joblib
cd backend && uvicorn main:app --reload
```
Docs: http://127.0.0.1:8000/docs

Test:
```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" \
  -d '{"Avg_Daily_Usage_Hours":5,"Daily_Unlocks":150,"Study_Hours":3,"Physical_Activity_Hours":1,"Sleep_Hours_Per_Night":6}'
```

## 3. Deploy the API (Render, free tier)

1. Make sure `backend/models/model.joblib` is committed (a demo one is included).
2. Render > New > Blueprint > pick this repo (uses `render.yaml`).
3. Check `https://<your-service>.onrender.com/health`.

## Notes
- Python 3.12 + scikit-learn 1.9.0 (pinned). A .joblib must be loaded with the same sklearn version it was saved with.
- Never include `Mental_Health_Score` (the target) among the input features.
- The web demo uses a compact boosted-tree model distilled from the Random Forest, so sliders update instantly offline.
- Auth is handled by Supabase (passwords never touch your code). The embedded model is still public in the page source, so login protects *history*, not the predictor itself.
- Account deletion: users can clear their history in-app; deleting the auth user itself is done from the Supabase dashboard.
