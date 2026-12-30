# AI-Powered Hand Gesture Math Solver

Write a math problem in the air with your index finger and send the drawing to Google Gemini for a solution. The app combines real-time hand tracking, image processing, and a Streamlit interface.

## How it works

1. The webcam captures your hand.
2. MediaPipe and CVZone identify finger positions.
3. OpenCV draws the index-finger movement on a canvas.
4. Raising four fingers sends the drawing to Gemini.
5. The answer appears in the Streamlit interface.

## Gestures

| Gesture | Action |
| --- | --- |
| Index finger only | Draw |
| Thumb only | Clear the canvas |
| Four fingers, thumb down | Submit the drawing |

## Technologies

Python, OpenCV, CVZone, MediaPipe, NumPy, Pillow, Streamlit, and Google Gen AI SDK.

## Run locally

Use Python 3.11 and a computer with a webcam. The camera is accessed by the machine running Streamlit.

On Windows PowerShell, open a terminal in this folder and run

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:GEMINI_API_KEY = "your_gemini_api_key"
.\.venv\Scripts\python.exe -m streamlit run project.py
```

On macOS or Linux, use

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export GEMINI_API_KEY="your_gemini_api_key"
.venv/bin/python -m streamlit run project.py
```

Open the local URL shown in the terminal. Enable **Run**, draw your problem, and raise four fingers to submit. Lower your hand before submitting again. An internet connection and a Gemini API key are required for solving.

## Project files

- `project.py` — application code
- `mathgesture.jpeg` — interface banner
- `requirements.txt` — Python dependencies

## Troubleshooting

- If the webcam is unavailable, close other camera apps and toggle **Run** off and on.
- Improve lighting if hand tracking is unreliable.
- Gemini may return a temporary busy response. The app retries several times. If it still fails, wait and submit again.
