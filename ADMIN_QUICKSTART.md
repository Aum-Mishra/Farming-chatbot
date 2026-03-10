# Admin System Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Start the Backend (5 seconds)

```bash
cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1"
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

✅ Backend running on `http://localhost:8000`

### Step 2: Start the Frontend (10 seconds)

Open a new terminal:

```bash
cd "d:\Work\Hack\AISMIS - Chatbot\Chatbot Fam 1\Design Chatbot UI"
npm run dev
```

✅ Frontend running on `http://localhost:5175`

### Step 3: Access the Chatbot (30 seconds)

1. Open browser: `http://localhost:5175`
2. Look at the **left sidebar**
3. Click **"Admin Panel"** button (top of sidebar)
4. Modal opens with admin interface

### Step 4: Upload Your First Crop PDF (60 seconds)

**Tab: Upload PDF**

1. Enter crop name: `wheat` (or any crop)
2. Click the upload area
3. Select a PDF file (any PDF works)
4. Click **"Upload PDF"**
5. ✅ Success! Crop created with FAISS index

### Step 5: View Uploaded Crops (30 seconds)

**Tab: Manage Crops**

See your crop listed with:
- 📄 Number of PDFs
- 📊 Number of chunks extracted
- 🔄 Rebuild button
- 🗑️ Delete button

## 📋 Common Tasks

### Task 1: Add More PDFs to Existing Crop

1. Go to **Upload PDF** tab
2. Enter same crop name: `wheat`
3. Select new PDF
4. Click **Upload**
5. ✅ Index updated automatically

### Task 2: Delete a Single Document

1. Go to **Manage Crops** tab
2. Find your crop
3. Hover over the crop card
4. Click delete (×) on the document
5. Confirm deletion
6. ✅ Index rebuilt automatically

### Task 3: Rebuild Index Manually

1. Go to **Manage Crops** tab
2. Click 🔄 button on crop
3. Confirm
4. Wait for rebuild
5. ✅ Fresh index created

### Task 4: Delete Entire Crop

⚠️ **WARNING: This is permanent!**

1. Go to **Manage Crops** tab
2. Click 🗑️ button on crop
3. Read warning carefully
4. Confirm deletion
5. ✅ Crop deleted with all data

## 💬 Using the Chatbot

### For Users (Farmers)

1. Go to **main chat area** (right side)
2. At the top, select your crop from dropdown
3. Ask a question about that crop
4. AI answers based on **ONLY that crop's documents**

### Important!

- ⚠️ **Each crop is isolated** - No mixing of data
- ✅ **Answers for wheat** come only from wheat PDFs
- ✅ **Answers for rice** come only from rice PDFs
- ✅ **No information leakage** between crops

## 📁 Data Structure

Your uploads are stored here:

```
backend/data/crops/
├── wheat/
│   ├── document1.pdf          ← You uploaded
│   ├── document2.pdf          ← You uploaded
│   ├── index.faiss            ← Auto-generated
│   └── metadata.pkl           ← Auto-generated
│
├── rice/
│   ├── guidelines.pdf         ← You uploaded
│   ├── index.faiss            ← Auto-generated
│   └── metadata.pkl           ← Auto-generated
│
└── corn/
    └── ...
```

## 🎨 Admin Panel Tabs Explained

### Upload PDF Tab

**Purpose:** Add new documents to crops

**Fields:**
- **Crop Name**: Text input (e.g., "wheat", "rice")
- **PDF File**: Click to select PDF
- **Upload Button**: Submits the upload

**What happens:**
1. Creates folder if doesn't exist
2. Saves your PDF
3. Automatically extracts text
4. Creates FAISS index
5. Ready for queries!

### Manage Crops Tab

**Purpose:** View and manage existing crops

**Shows:**
- All crops with 📄 PDF count
- 📊 Chunk count (text segments)
- Per-crop buttons:
  - 🔄 Rebuild index (re-process all PDFs)
  - 🗑️ Delete crop (permanent!)
- Per-document × to delete single files

## ✅ Verification Checklist

After setup, verify everything works:

- [ ] Backend running (no errors in terminal)
- [ ] Frontend running (can access localhost:5175)
- [ ] Admin Panel button visible in sidebar
- [ ] Can upload PDF without errors
- [ ] Crop appears in "Manage Crops" tab
- [ ] Can select crop in chat dropdown
- [ ] Chat works with crop selection

## 🔍 Troubleshooting

### Issue: "Admin Panel" button not showing

**Solution:**
- Refresh browser
- Clear cache
- Restart frontend: `npm run dev`

### Issue: Upload fails with error

**Solution:**
1. Verify PDF is not corrupted
2. Try different PDF file
3. Check backend logs
4. Restart backend

### Issue: Can't see uploaded crops

**Solution:**
1. Refresh page
2. Check `backend/data/crops/` folder exists
3. Verify backend logs show success
4. Try uploading again

### Issue: Chat doesn't use crop documents

**Solution:**
1. Make sure crop is selected in dropdown
2. Upload at least one PDF for that crop
3. Close and reopen admin panel
4. Verify crop shows in "Manage Crops" tab
5. Try different question

### Issue: Index rebuild takes forever

**Solution:**
- Normal for large PDFs (20+ pages)
- Typical: 10-30 seconds for 5-20 PDFs
- Be patient, don't refresh
- Check backend logs for progress

## 📊 Expected Performance

| Operation | Time |
|-----------|------|
| Upload small PDF (5 pages) | 2-5 seconds |
| Upload large PDF (50 pages) | 10-30 seconds |
| Rebuild index (5-10 PDFs) | 15-30 seconds |
| First chat query (load index) | 1-2 seconds |
| Second chat query (cached) | <1 second |

## 🔐 Security Notes

**Important Safety Rules:**

1. **Crop Isolation** - 100% guaranteed
   - No data mixing between crops
   - Each crop's documents are isolated
   - Chat uses only selected crop

2. **Data Safety**
   - All data stored locally
   - No cloud sync
   - Deletions are permanent
   - Consider backup before major deletions

3. **No Authentication**
   - Single admin mode (by design)
   - Run on trusted network only
   - No user login required

## 📚 API Endpoints (If Needed)

All endpoints are documented in [ADMIN_SYSTEM.md](./ADMIN_SYSTEM.md).

Example using curl:

```bash
# Get all crops
curl http://localhost:8000/api/admin/crops

# Upload PDF
curl -X POST http://localhost:8000/api/admin/upload-pdf \
  -F "crop=wheat" \
  -F "file=@myfile.pdf"
```

## 🎓 Example Workflow

### Day 1: Setup Admin Panel

1. ✅ Start backend and frontend
2. ✅ Open Admin Panel
3. ✅ Upload rice farming guide PDF
4. ✅ See "rice" crop created with FAISS index

### Day 2: Add More Crops

1. ✅ Admin uploads wheat guide
2. ✅ Admin uploads corn guide
3. ✅ Now have 3 crops in system

### Day 3: Farmer Uses Chat

1. Farmer selects "rice" crop
2. Farmer asks: "When should I harvest rice?"
3. AI searches rice PDF index
4. AI answers based on rice guide only
5. ✅ No info from wheat or corn

### Day 4: Update Rice Guide

1. Admin goes to Manage Crops
2. Admin deletes old rice PDF
3. Admin uploads new rice guide
4. Index automatically rebuilt
5. ✅ Farmer gets updated answers

## 🚀 Pro Tips

### Tip 1: Organize Your PDFs

**Good:**
- `wheat_farming_2024.pdf` (descriptive name)
- `rice_planting_guide.pdf` (clear purpose)

**Less ideal:**
- `document.pdf` (not descriptive)
- `file123.pdf` (unclear purpose)

### Tip 2: One Crop Per Upload

**Recommended workflow:**
1. All wheat documents → upload to "wheat" crop
2. All rice documents → upload to "rice" crop
3. All corn documents → upload to "corn" crop

**Isolation guarantee:**
- Each crop indexed separately
- Query on wheat won't touch rice/corn data
- Perfect separation!

### Tip 3: Regular Index Rebuilds

If you edit PDF documents:
1. Update files locally
2. Upload new version
3. Old version auto-deleted and re-indexed
4. ✅ Always current

### Tip 4: Test After Upload

After uploading PDF:
1. Go to chat area
2. Select the crop
3. Ask a test question
4. Verify answers are from your PDF
5. ✅ Confirms it's working

## 📞 Need Help?

1. **Check logs**: Look at backend/frontend terminal output
2. **Read docs**: See [ADMIN_SYSTEM.md](./ADMIN_SYSTEM.md) for detailed info
3. **Verify setup**: Ensure port 8000 and 5175 are accessible
4. **Restart**: Sometimes a fresh start fixes issues

## ✨ Key Features Recap

- ✅ **Simple Upload**: Click, select PDF, upload
- ✅ **Auto-Indexing**: FAISS created automatically
- ✅ **Strict Isolation**: Each crop 100% separate
- ✅ **Easy Management**: View, rebuild, delete crops
- ✅ **Crop Statistics**: See chunks, PDF count
- ✅ **One-Click Delete**: Remove unwanted crops
- ✅ **Error Handling**: Clear error messages
- ✅ **Beautiful UI**: Matches chatbot design

## 🎯 Next Steps

1. **Try it out**: Upload a PDF and ask questions
2. **Test isolation**: Try different crops, verify answers change
3. **Explore features**: Try rebuild and delete buttons
4. **Read full docs**: Check [ADMIN_SYSTEM.md](./ADMIN_SYSTEM.md) for advanced usage

---

**You're all set!** 🎉 The admin panel is ready to use. Start uploading your crop guides and help farmers get better answers!
