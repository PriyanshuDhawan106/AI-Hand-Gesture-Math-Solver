import cvzone
import cv2
from cvzone.HandTrackingModule import HandDetector
import numpy as np
from PIL import Image
import streamlit as st
import time
import os
from google.genai import errors
#stream lit code
st.set_page_config(layout="wide")
st.image('mathgesture.jpeg')

run = st.checkbox('Run', value=True)


@st.cache_resource
def get_detector():
    return HandDetector(staticMode=False, maxHands=1, modelComplexity=1, detectionCon=0.7, minTrackCon=0.5)

detector = get_detector()

#get the info of hand gesture
def getHandInfo(img):
    hands, img = detector.findHands(img, draw=False, flipType=True)

    # Check if any hands are detected
    if hands:

        hand = hands[0]
        lmList = hand["lmList"]

        fingers = detector.fingersUp(hand)
        return fingers, lmList
    else:
        return None

# detects the drawings
def draw(info, prev_pos, canvas):
    fingers, lmList = info
    current_pos = None
    if fingers == [0, 1, 0, 0, 0]:
        current_pos = lmList[8][0:2]
        if prev_pos is None: prev_pos = current_pos
        cv2.line(canvas, current_pos, prev_pos, (255, 0, 255), 10)
    elif fingers == [1, 0, 0, 0, 0]:
        canvas = np.zeros_like(canvas)

    return current_pos, canvas

#send the image to the ai
def sendToAI(canvas,fingers):
    if fingers == [1,1,1,1,0]:
         pil_image = Image.fromarray(canvas)
         from google import genai

         api_key = os.environ.get("GEMINI_API_KEY")
         if not api_key:
             return "Set GEMINI_API_KEY before starting the app."
         client = genai.Client(api_key=api_key)

         for attempt in range(3):
             try:
                 response = client.models.generate_content(
                     model="gemini-3.5-flash-lite",
                     contents=["Solve this Math problem", pil_image])
                 return response.text
             except errors.APIError as exc:
                 if exc.code in (429, 500, 503) and attempt < 2:
                     time.sleep(2 ** attempt)
                     continue
                 return f"Gemini request failed (HTTP {exc.code}). Please try again later."

@st.fragment(run_every=0.25 if run else None)
def update_camera():
    if not run:
        camera = st.session_state.pop("camera", None)
        if camera is not None:
            camera.release()
        st.session_state.pop("camera_failed", None)
        st.session_state.prev_pos = None
        st.info("Camera paused.")
        return

    if st.session_state.get("camera_failed", False):
        st.error("Cannot read the webcam. Close other camera apps, then toggle Run off and on.")
        return

    if "camera" not in st.session_state:
        camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not camera.isOpened():
            camera.release()
            camera = cv2.VideoCapture(0)
        if not camera.isOpened():
            camera.release()
            st.session_state.camera_failed = True
            st.error("Cannot open the webcam. Close other camera apps, then toggle Run off and on.")
            return
        st.session_state.camera = camera

    success, img = st.session_state.camera.read()
    if not success or img is None:
        st.session_state.camera.release()
        del st.session_state.camera
        st.session_state.camera_failed = True
        st.error("No webcam frame received. Toggle Run off and on to retry.")
        return

    img = cv2.flip(img, 1)
    if "canvas" not in st.session_state or st.session_state.canvas.shape != img.shape:
        st.session_state.canvas = np.zeros_like(img)
        st.session_state.prev_pos = None
    canvas = st.session_state.canvas
    info = getHandInfo(img)
    if info:
        fingers, _ = info
        prev_pos, canvas = draw(info, st.session_state.get("prev_pos"), canvas)
        st.session_state.prev_pos = prev_pos
        if fingers == [1, 1, 1, 1, 0]:
            if not st.session_state.get("gesture_submitted", False):
                st.session_state.gesture_submitted = True
                st.session_state.answer = sendToAI(canvas, fingers)
        else:
            st.session_state.gesture_submitted = False
    else:
        st.session_state.prev_pos = None
        st.session_state.gesture_submitted = False
    st.session_state.canvas = canvas
    camera_col, answer_col = st.columns([3, 2])
    with camera_col:
        st.image(cv2.addWeighted(img, 0.7, canvas, 0.3, 0), channels="BGR")
    with answer_col:
        st.subheader("Answer")
        if st.session_state.get("answer"):
            st.markdown(st.session_state.answer)
        else:
            st.caption("Draw with your index finger, then raise four fingers to solve.")

update_camera()
