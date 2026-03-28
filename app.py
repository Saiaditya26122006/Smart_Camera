import os
import json
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)


def _requests_session() -> requests.Session:
    s = requests.Session()
    retry = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=0.6,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"POST"}),
        raise_on_status=False,
    )
    s.mount("https://", HTTPAdapter(max_retries=retry))
    return s


_session = _requests_session()


@app.route("/")
def index():
    """Serve the main HTML page."""
    # Serve the single-page app from the project root
    return send_from_directory(".", "index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Receive a base64-encoded image from the frontend,
    send it to Gemini Vision API, and return the identified objects.
    """
    data = request.get_json()

    if not data or "image" not in data:
        return jsonify({"error": "No image provided"}), 400

    mode = data.get("mode", "standard")
    role = data.get("role", "general")
    user_question = (data.get("question") or "").strip()

    # The frontend sends: "data:image/jpeg;base64,/9j/4AAQ..."
    # We need to split off the header part
    image_data = data["image"]

    if "," in image_data:
        header, base64_data = image_data.split(",", 1)
        # Extract media type e.g. "image/jpeg"
        media_type = header.split(":")[1].split(";")[0]
    else:
        base64_data = image_data
        media_type = "image/jpeg"

    # Read Gemini API key from environment
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return jsonify({"error": "GEMINI_API_KEY environment variable not set on the server."}), 500

    try:
        # Choose model based on requested mode, with env overrides.
        default_model = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
        fast_model = os.environ.get("GEMINI_MODEL_FAST", default_model)
        detailed_model = os.environ.get("GEMINI_MODEL_DETAILED", "gemini-2.0-flash")

        if mode == "fast":
            model_name = fast_model
        elif mode == "detailed":
            model_name = detailed_model
        else:
            model_name = default_model

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"

        # Role-specific guidance to make results feel unique.
        if role == "safety":
            role_instructions = (
                "You are a safety inspector. Focus on potential hazards in the scene "
                "(tripping hazards, blocked exits, unsafe equipment use, crowding, sharp objects, etc.) "
                "and suggest practical safety improvements."
            )
        elif role == "study":
            role_instructions = (
                "You are a study coach. Focus on whether this is a good environment for studying or working, "
                "including lighting, posture hints, clutter, distractions, and organization. "
                "Suggest concrete improvements to productivity and focus."
            )
        elif role == "creator":
            role_instructions = (
                "You are a content creator coach. Focus on aesthetics, composition, lighting, and how this scene "
                "would look in a photo or video. Suggest improvements for thumbnails, streams, or social media posts."
            )
        else:
            role_instructions = (
                "You are a helpful visual assistant. Provide practical, friendly insights about the scene."
            )

        question_instructions = ""
        if user_question:
            question_instructions = (
                f'Also answer this user question about the image in a friendly but concise way, and put it under '
                f'"qa" as an array with one object with fields "question" and "answer": "{user_question}".'
            )

        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "inlineData": {
                                "data": base64_data,
                                "mimeType": media_type,
                            }
                        },
                        {
                            "text": (
                                f"{role_instructions} "
                                "Analyze this image and identify all the objects you can see. "
                                "For each object, provide: the object name, a confidence level "
                                "(high/medium/low), and a brief one-sentence description. "
                                "Also give an overall scene description in 1-2 sentences, "
                                "and 3-7 short, high-level scene tags that summarize the environment. "
                                "Then provide up to 3 short, practical recommendations under an 'advice' field, "
                                "each as a bullet-style sentence.\n"
                                f"{question_instructions} "
                                "Respond ONLY with a valid JSON object in this exact format, no extra text:\n"
                                "{\n"
                                '  "scene": "Overall scene description here",\n'
                                '  "tags": ["tag one", "tag two", "..."],\n'
                                '  "advice": [\n'
                                '    "Short recommendation one",\n'
                                '    "Short recommendation two",\n'
                                '    "Short recommendation three"\n'
                                "  ],\n"
                                '  "objects": [\n'
                                '    {"name": "Object Name", "confidence": "high", "description": "Brief description"},\n'
                                "    ...\n"
                                "  ],\n"
                                '  "qa": [\n'
                                '    {"question": "User question here", "answer": "Concise answer here"}\n'
                                "  ]\n"
                                "}"
                            )
                        },
                    ]
                }
            ]
        }

        r = _session.post(
            url,
            params={"key": api_key},
            headers={"Content-Type": "application/json"},
            data=json.dumps(payload),
            timeout=30,
        )

        if r.status_code != 200:
            return jsonify({
                "error": f"Gemini API error: {r.status_code}",
                "details": r.text,
            }), 502

        gemini_response = r.json()

        # Extract text parts from Gemini response
        text_chunks = []
        for candidate in gemini_response.get("candidates", []):
            content = candidate.get("content", {})
            for part in content.get("parts", []):
                if "text" in part:
                    text_chunks.append(part["text"])

        response_text = "\n".join(text_chunks).strip()

        # Clean up any potential markdown code fences (opening and closing)
        if response_text.startswith("```"):
            response_text = response_text.split("```", 1)[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]

        result = json.loads(response_text.strip())
        return jsonify(result)

    except json.JSONDecodeError:
        return jsonify({
            "scene": "Analysis complete.",
            "objects": [{"name": "Result", "confidence": "high", "description": response_text if response_text else "No response text available."}]
        })
    except requests.exceptions.RequestException as e:
        # This commonly happens due to firewall/antivirus/proxy/VPN aborting HTTPS connections on Windows.
        return jsonify({
            "error": "Network error while contacting Gemini API.",
            "details": str(e),
            "hint": "If you see ConnectionAbortedError(10053), allow Python through firewall/antivirus or try a different network/VPN off.",
        }), 502
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("WARNING: GEMINI_API_KEY environment variable not set!")
        print("Set it with: export GEMINI_API_KEY='your-key-here'")
    else:
        print("GEMINI_API_KEY found.")
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting Smart Camera server at http://0.0.0.0:{port}")
    app.run(host="0.0.0.0", debug=False, port=port)
