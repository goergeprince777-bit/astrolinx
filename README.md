# AstroLinx

A Flask + Gemini API chatbot with a twilight-sky background, a transparent glass chat panel, and an animated wordmark that shifts colors on hover.

## Files in this project

```
astrolinx/
├── app.py                  → Flask backend, talks to Gemini
├── requirements.txt        → Python packages to install
├── Procfile                → tells Railway how to run the app
├── runtime.txt             → pins the Python version
├── .env                    → your real API key (never upload this)
├── .env.example             → template showing what .env should contain
├── .gitignore               → tells Git/GitHub to skip .env and junk files
├── templates/
│   └── index.html           → the chat page
└── static/
    ├── css/style.css        → all the styling and animations
    ├── js/script.js         → chat logic (sending/receiving messages)
    └── images/sky-bg.png    → your background image
```

## 1. Get a Gemini API key

1. Go to https://aistudio.google.com/apikey
2. Click "Create API key" and copy it.

## 2. Test it on your computer (optional but recommended)

1. Open the `.env` file in this folder.
2. Replace `your_gemini_api_key_here` with the key you copied.
3. Open a terminal in this folder and run:
   ```
   pip install -r requirements.txt
   python app.py
   ```
4. Open `http://localhost:5000` in your browser.
5. If you get a "model not found" error, visit `http://localhost:5000/api/models` — it lists every model name your key can actually use. Copy the correct one into `GEMINI_MODEL` in `.env`.

## 3. Upload to GitHub (your usual method)

1. Create a new GitHub repository (e.g. `astrolinx`).
2. Drag and drop **all the files and folders above** into it — including the `templates` and `static` folders with their subfolders intact.
   - GitHub's drag-and-drop sometimes flattens folders. After uploading, check that you still see `templates/index.html` and `static/css/style.css` as separate nested paths, not loose files at the root. If they got flattened, create the folders manually in GitHub ("Add file" → "Create new file" → type `templates/index.html` as the name) and paste the content in.
3. **Do not upload your real `.env` file's contents publicly** — `.gitignore` will keep it out automatically if you're using Git normally, but the drag-and-drop web uploader ignores `.gitignore`. So for the web-upload method: skip uploading `.env` itself, and only upload `.env.example`.

## 4. Deploy on Railway

1. Create a new Railway project from your GitHub repo.
2. Go to the **Variables** tab and add:
   - `GEMINI_API_KEY` = your real key
   - `GEMINI_MODEL` = `gemini-2.5-flash` (or whatever `/api/models` showed you)
3. Railway will detect the `Procfile` and run `gunicorn app:app` automatically.
4. Once deployed, open your Railway URL — your chatbot is live.

## What the design does

- **Background**: your uploaded sky image, fixed and full-screen, with a soft dark gradient overlay so text stays readable.
- **Chat panel**: glassmorphic — semi-transparent with a blur, so the sky shows through. No sparkle/particle effects around the text, by design.
- **Wordmark**: "AstroLinx" sits in plain cream text at rest. Hover it and a sunset-to-twilight gradient sweeps across the letters smoothly — a color shift, not particles.
- **Motion**: the brand fades in, then the chat panel rises into place, then messages animate in individually as they arrive.
