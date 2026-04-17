#!/bin/bash
# Initialize Git repository for submission

echo "🚀 Initializing Recipe Extractor & Meal Planner for GitHub"
echo ""

# Initialize git
if [ ! -d ".git" ]; then
    git init
    echo "✅ Git initialized"
else
    echo "⚠️  Git already initialized"
fi

# Add all files
git add .
echo "✅ Files staged"

# Create initial commit
git commit -m "Initial commit: Recipe Extractor & Meal Planner - Complete working application with FastAPI backend, React frontend, PostgreSQL database, and LangChain + Gemini integration"
echo "✅ Initial commit created"

echo ""
echo "📝 Next steps:"
echo "1. Create a new repository on GitHub (https://github.com/new)"
echo "2. Run these commands:"
echo ""
echo "   git remote add origin https://github.com/YOUR_USERNAME/recipe-extractor.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "3. Deploy backend to Railway or Render"
echo "4. Deploy frontend to Vercel or Netlify"
echo "5. Update deployment links in submission"
echo ""
echo "🎉 Ready for submission!"
