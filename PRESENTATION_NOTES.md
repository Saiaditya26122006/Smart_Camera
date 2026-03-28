markdown# Smart Camera - Presentation Notes

## Architecture Explanation (30%)

### Flow (say this out loud):
"The user opens the app in their browser. They click Start Camera,
which uses the browser's built-in MediaDevices API to access the webcam.
When they click Capture, the current video frame is drawn onto a hidden
canvas and converted to a Base64 JPEG image. This image is sent via a
POST request to our Flask backend at the /analyze endpoint. Flask extracts
the image, selects the right Gemini model based on the quality mode chosen,
builds a role-specific prompt, and calls the Google Gemini REST API. Gemini
returns a structured JSON response with scene, objects, tags, advice, and
Q&A. Flask parses this and sends it back to the frontend, where it is
rendered as object cards, tags, and smart suggestions."

### Why we chose these services:
- Gemini over YOLO/TensorFlow: No model training needed, understands context
  not just objects, faster to build, handles scene description naturally
- Flask over FastAPI: Simpler for a prototype, no async complexity needed
- Vanilla JS: Zero build tools, runs instantly in any browser

### Cost Analysis:

| Scale       | Analyses/Day | Tokens/Month  | Est. Cost/Month |
|-------------|-------------|---------------|-----------------|
| 1 user      | 10          | ~300,000      | ~$0.02 - $0.05  |
| 100 users   | 10 each     | ~30,000,000   | ~$2 - $5        |
| 1000 users  | 10 each     | ~300,000,000  | ~$20 - $50      |

Gemini Flash pricing: ~$0.075 per 1 million input tokens (very affordable)

### Future Improvements:
- Deploy on Google Cloud Run (natural fit with Gemini)
- Add real-time continuous analysis (live mode every 3 seconds)
- Add bounding box overlays on detected objects
- Build analysis history so users can compare sessions
- Add document upload so Study Coach can reference actual class material

---

## AI Documentation (10%)

### Case 1 - google-genai SDK crash:
- AI suggested using the google-genai Python SDK
- Error: TypeError: _TypedDictMeta.__new__() got an unexpected keyword
  argument 'extra_items'
- Fix: Removed the SDK entirely, switched to raw requests HTTP calls
  directly to the Gemini REST API

### Case 2 - API Key misread:
- AI generated os.environ.get("your-key-here") literally
- Error: "GEMINI_API_KEY environment variable not set on the server"
- Fix: Corrected to os.environ.get("GEMINI_API_KEY") and set the real
  key properly in the terminal session before running

### Case 3 - Gemini 404 model error:
- AI suggested using gemini-1.5-flash with the v1beta endpoint
- Error: 404 Not Found returned from Gemini API
- Fix: Switched to gemini-flash-latest and gemini-2.0-flash, added
  environment variable override for flexibility

---

## Troubleshooting - Know These Cold (30%)

Q: Walk me through what happens when I click Capture?
A: Canvas draws the video frame → converts to base64 JPEG → POST to
   /analyze → Flask builds prompt → calls Gemini → parses JSON →
   displayResults() renders everything on screen

Q: Why Gemini instead of a traditional CV model like YOLO?
A: No training data needed, understands full scene context not just
   bounding boxes, and we can customize output via prompting

Q: What does Flask actually do in this app?
A: Extracts base64 image, picks model based on mode, builds role-specific
   prompt, calls Gemini REST API with retries, strips JSON fences,
   returns parsed dict to frontend

Q: How does the role selector change the output?
A: It changes the system prompt sent to Gemini. Safety mode looks for
   hazards, Study mode gives educational context, Creator mode gives
   content ideas, General mode gives balanced analysis

Q: What happens if the Gemini API call fails?
A: requests.exceptions.RequestException is caught and a helpful JSON
   error message is returned to the frontend instead of crashing

Q: How does the quality selector work?
A: The mode param selects between gemini-flash-latest for fast responses
   and gemini-2.0-flash for detailed analysis

---

## Demo Script (2 minutes)

1. Open http://localhost:5000
2. Click Start Camera - show live feed
3. Point at something on your desk
4. Click Capture - show scene, objects, tags, suggestions
5. Switch role to Study Coach - capture again - show different advice
6. Type a question in Ask the Scene - show Q&A response
7. Switch to Detailed mode - show richer output
