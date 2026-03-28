markdown# Smart Camera 🎯
An AI-powered object detection and scene analysis app using Google Gemini Vision API.

## Tech Stack
- Frontend: HTML + CSS + Vanilla JavaScript
- Backend: Python 3 + Flask
- AI: Google Gemini API (gemini-flash-latest / gemini-2.0-flash)

## How to Run
1. Install dependencies:
   pip install -r requirements.txt

2. Set your Gemini API key:
   Windows: set GEMINI_API_KEY=your_key_here
   Mac/Linux: export GEMINI_API_KEY=your_key_here

3. Start the server:
   python app.py

4. Open your browser at:
   http://localhost:5000

## Architecture Flow
Camera (Browser) → Canvas → Base64 JPEG → POST /analyze → Flask Backend → Gemini API → JSON Response → UI Display

## Features
- Live camera feed with frame capture
- Object detection and scene description
- 3 quality modes: Fast / Balanced / Detailed
- 4 perspective roles: General / Safety / Study Coach / Content Creator
- Ask a question about the scene (Q&A mode)
- Smart suggestions based on what the camera sees

## Known Limitations
- Runs locally only (no cloud deployment yet)
- No bounding boxes on detected objects
- No analysis history between sessions
# 📷 Smart Camera – Object Detection App

A web-based smart camera that uses **Google Gemini Vision** to identify objects in real time via your webcam.

---

## 🗂 Project Structure

```
smart-camera/
├── app.py              ← Python backend (Flask server)
├── requirements.txt    ← Python dependencies
├── README.md           ← This file
└── static/
    └── index.html      ← Frontend (camera UI)
```

---

## ⚙️ Setup (one-time)

### 1. Install Python dependencies
Open a terminal in the `smart-camera/` folder and run:
```bash
pip install -r requirements.txt
```

### 2. Set your Gemini API key
**Mac / Linux:**
```bash
export GEMINI_API_KEY="your-api-key-here"
```
**Windows (Command Prompt):**
```cmd
set GEMINI_API_KEY=your-api-key-here
```
**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="your-api-key-here"
```

> 🔑 Get your API key at `https://aistudio.google.com` (Gemini API)

---

## 🚀 Run the App

```bash
python app.py
```

Then open your browser and go to:
```
http://localhost:5000
```

---

## 🎮 How to Use

1. Click **"Start Camera"** – allow browser camera permission when prompted
2. Point camera at any object or scene
3. Click **"📸 Capture & Analyze"**
4. Wait ~2–3 seconds for Gemini to identify all objects
5. See results with object names, confidence levels, and descriptions

---

## 🏗 Architecture

```
Browser (HTML/CSS/JS)
       │
       │  POST /analyze  { image: base64 }
       ▼
Flask Server (app.py)
       │
       │  Direct HTTP call to Gemini REST API
       ▼
Gemini Vision API (e.g. gemini-flash-latest)
       │
       │  JSON response { scene, objects[] }
       ▼
Flask Server → Browser
```

| Component | Technology | Why |
|-----------|-----------|-----|
| Backend | Python + Flask | Lightweight, easy to understand |
| Frontend | Vanilla HTML/CSS/JS | No build tools needed |
| AI Model | Gemini gemini-2.0-flash-001 | Fast, low-latency vision + JSON |
| Image transfer | Base64 over JSON | Simple, no file storage needed |

---

## 💰 Cost Notes (Gemini API)

Actual pricing depends on the Gemini model and current Google rates.  
Check the latest pricing at `https://ai.google.dev/pricing` and estimate based on your expected number of daily image analyses.

---

## 🔮 Future Improvements

- **Object history** – save past scans with timestamps to a database
- **Bounding boxes** – draw boxes around detected objects on the image
- **Live stream mode** – auto-analyze every N seconds
- **Mobile app** – wrap in React Native or a PWA for phone use
- **Multi-language** – return results in the user's preferred language
- **Custom prompts** – let users ask specific questions about the image

---

## 🐛 Troubleshooting

| Problem | Fix |
|---------|-----|
| "Camera access denied" | Allow camera in browser settings |
| "Could not reach the server" | Make sure `python app.py` is running |
| "Invalid API key" | Double-check your `GEMINI_API_KEY` value |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |
