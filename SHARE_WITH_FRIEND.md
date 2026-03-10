# 📤 How to Share This Project with Your Friend

## Option 1: GitHub (Recommended)

### Step 1: Create a GitHub Repository
1. Go to [GitHub.com](https://github.com)
2. Sign in (create account if needed)
3. Click **New repository** button
4. Repository name: `AISMIS-Chatbot` or similar
5. Description: "Agricultural Farming ChatBot with Weather, Prices, Schemes, and Voice Support"
6. Choose **Public** (so your friend can access)
7. **DO NOT** initialize README (you already have one)
8. Click **Create repository**

### Step 2: Push to GitHub
After creating the GitHub repo, you'll see commands. Run these in PowerShell:

```powershell
cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1"

# Add GitHub as remote
git remote add origin https://github.com/YOUR_USERNAME/AISMIS-Chatbot.git

# Create main branch and push
git branch -M main
git push -u origin main
```

**Your repo is now on GitHub!** Copy the URL and share with your friend.

---

## Option 2: GitLab

Same process, but use GitLab.com instead of GitHub.com

---

## Option 3: Share as ZIP File

If your friend doesn't use Git:

1. Open File Explorer
2. Navigate to parent of "Chatbot Fam 1" folder
3. Right-click → **Send to** → **Compressed (zipped) folder**
4. Rename to `AISMIS-Chatbot-v1.0.zip`
5. Share via email or file transfer

**Friend should then:**
1. Extract ZIP file
2. Follow `SETUP_INSTRUCTIONS.md` in the folder

---

## 🎯 Share This Link with Your Friend

**GitHub Repository:**
```
https://github.com/YOUR_USERNAME/AISMIS-Chatbot
```

**Tell your friend to:**
```powershell
git clone https://github.com/YOUR_USERNAME/AISMIS-Chatbot.git
cd AISMIS-Chatbot
# Then follow SETUP_INSTRUCTIONS.md
```

---

## 📝 What Your Friend Receives

When they clone/download:

✅ `backend/` - FastAPI server with all ML models  
✅ `Design Chatbot UI/` - React frontend  
✅ `requirements.txt` - All Python dependencies  
✅ `package.json` - Frontend dependencies  
✅ `.gitignore` - Excludes large files automatically  
✅ `SETUP_INSTRUCTIONS.md` - **Complete setup guide**  
✅ `QUICK_START.md` - Quick reference  
✅ `mand_price.csv` - Price data (74 records)  
✅ `schemes_export.csv` - Scheme data (110 records)  

❌ `.venv/` - **NOT included** (they create their own)  
❌ `node_modules/` - **NOT included** (they run npm install)  

---

## 🔐 Future Updates

When you make changes:

```powershell
cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1"

# Make your changes...

# Commit changes
git add .
git commit -m "Description of what you changed"

# Push to GitHub
git push origin main
```

Your friend can then pull latest version:
```powershell
git pull origin main
```

---

## ✅ Checklist Before Sharing

- [ ] Git initialized (`git init` done)
- [ ] Files committed (`git commit` done)
- [ ] `.gitignore` created (to exclude .venv and node_modules)
- [ ] `SETUP_INSTRUCTIONS.md` created and clear
- [ ] GitHub repo created (or alternative service)
- [ ] Repo pushed to GitHub (`git push` done)
- [ ] Repository link tested (can clone successfully)
- [ ] `.env.example` created with placeholder values (if needed)

---

## 🧪 Test Your Setup

Before sharing, verify everything works:

```powershell
# Fresh clone test (optional)
git clone https://github.com/YOUR_USERNAME/AISMIS-Chatbot.git test-clone
cd test-clone

# Check files exist
ls backend/
ls "Design Chatbot UI/"
ls requirements.txt
ls SETUP_INSTRUCTIONS.md

# Then delete test-clone folder
```

---

**Share the GitHub link with your friend, they'll do:**
```
1. git clone <link>
2. Read SETUP_INSTRUCTIONS.md
3. Follow the simple 5-step setup
4. Start chatbot and enjoy!
```

🎉 **Done!** Your friend can now collaborate/contribute!
