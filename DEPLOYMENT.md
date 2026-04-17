# Deployment Guide

## 1. Initialize Git Repository

```bash
cd c:\Projects\Deep Klarity

# Initialize git
git init
git add .
git commit -m "Initial commit: Recipe Extractor & Meal Planner"

# Add remote (replace with your GitHub repo)
git remote add origin https://github.com/your-username/recipe-extractor.git
git branch -M main
git push -u origin main
```

## 2. Backend Deployment (Railway or Render)

### Option A: Railway (Recommended - Free tier with PostgreSQL)

1. **Connect GitHub**:
   - Go to https://railway.app
   - Create new project
   - Connect your GitHub repository

2. **Configure Environment**:
   ```
   GEMINI_API_KEY=your_gemini_api_key
   DATABASE_URL=your_railway_postgres_url
   ```

3. **Set Start Command**:
   - In Railway dashboard: `python main.py`
   - Port: 8000

4. **Get Backend URL**: 
   - https://your-project.railway.app

### Option B: Render

1. Go to https://render.com
2. Create new Web Service
3. Connect GitHub repo
4. Set build command: `pip install -r backend/requirements.txt`
5. Set start command: `cd backend && python main.py`
6. Add environment variables

## 3. Database Setup

### PostgreSQL on Railway:
1. In Railway project, click "New" → "Database" → "PostgreSQL"
2. Copy connection string to `DATABASE_URL`

### Or use Supabase:
1. Create account at https://supabase.com
2. Create new project
3. Copy connection string

## 4. Frontend Deployment (Vercel or Netlify)

### Option A: Vercel (Recommended for React)

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd frontend
vercel
```

### Option B: Netlify

1. Go to https://netlify.com
2. Connect GitHub repo
3. Set build: `npm run build`
4. Set publish: `build/`

### For Static HTML:
- Use Vercel: `vercel frontend/`
- Update API_BASE in index.html to point to backend

## 5. Environment Variables

### Backend (.env)
```
DATABASE_URL=postgresql://user:password@host:5432/recipe_db
GEMINI_API_KEY=your_free_tier_gemini_api_key
```

### Frontend (index.html)
```javascript
const API_BASE = "https://your-backend-url/api";
```

## 6. Update CORS (if needed)

In `backend/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:8000",
        "https://your-frontend-url.vercel.app"  # Add your frontend URL
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 7. Testing Deployed Application

```bash
# Test backend
curl https://your-backend-url/api/health

# Test frontend
Open https://your-frontend-url/

# Test full flow
1. Paste recipe URL
2. Click Extract
3. Verify response displays correctly
4. Go to History tab
5. Verify recipe appears in table
```

## 8. Screenshots for Submission

Take screenshots of:
1. Tab 1: Extract Recipe (with extracted recipe displayed)
2. Tab 2: Saved Recipes (history table)
3. Details Modal (opened from history)
4. Terminal showing successful deployment

## 9. Create Screen Recording

Use OBS Studio or Windows built-in (Win + G):
1. Record full application flow
2. Show recipe extraction
3. Show history view
4. Show modal details
5. Upload to Google Drive
6. Share the link

## Summary

After deployment, you'll have:
- ✅ GitHub repo: https://github.com/your-username/recipe-extractor
- ✅ Backend API: https://your-project.railway.app
- ✅ Frontend UI: https://your-app.vercel.app
- ✅ PostgreSQL DB: https://supabase.com or Railway
- ✅ Screenshots of all features
- ✅ Screen recording demo
