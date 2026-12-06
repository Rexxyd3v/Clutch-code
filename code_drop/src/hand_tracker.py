
import threading
import numpy as np
from collections import deque
from typing import Any, Optional, Tuple

from config import (
    CAMERA_ID,
    CAMERA_WIDTH,
    CAMERA_HEIGHT,
    SMOOTHING_FRAMES,
    SMOOTHING_WEIGHT,
    DETECTION_CONFIDENCE,
    TRACKING_CONFIDENCE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
)


class HandTracker:
    """Captures webcam and tracks a single hand to return cursor + grab state."""

    def __init__(self):
        self.cap: Optional[Any] = None
        self.hands: Optional[Any] = None
        self._cv2: Optional[Any] = None
        self._ready = False
        self._closing = False

        # Smoothing: moving average buffer + exponential smooth
        self._buffer: deque = deque(maxlen=SMOOTHING_FRAMES)
        self._smooth_x: float = WINDOW_WIDTH / 2
        self._smooth_y: float = WINDOW_HEIGHT / 2

        # Public state updated each frame
        self.cursor_x: float = WINDOW_WIDTH / 2
        self.cursor_y: float = WINDOW_HEIGHT / 2
        self.is_grabbing: bool = False
        self.hand_detected: bool = False

        # Load OpenCV + MediaPipe + Webcam asynchronously so the window opens immediately
        self._init_thread = threading.Thread(target=self._init_async, daemon=True)
        self._init_thread.start()

    def _init_async(self):
        if self._closing:
            return
        try:
            import cv2
            self._cv2 = cv2
        except Exception as e:
            print(f"[WARN] OpenCV load failed: {e}")
            return
        self._init_mediapipe()
        if self.hands is not None and not self._closing:
            self._init_camera()
        self._ready = True

    def _init_mediapipe(self):
        try:
            import mediapipe as mp
        except Exception as e:
            print(f"[WARN] MediaPipe load failed: {e}")
            self.hands = None
            return
        if not hasattr(mp, "solutions") or not hasattr(mp.solutions, "hands"):
            print("[WARN] mediapipe.solutions.hands unavailable — running with mouse/keyboard fallback.")
            self.hands = None
            return
        self.hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=DETECTION_CONFIDENCE,
            min_tracking_confidence=TRACKING_CONFIDENCE,
        )

    def _init_camera(self):
        cv2 = self._cv2
        if cv2 is None:
            return
        # Try without CAP_DSHOW first — avoids extra popup window
        cap = cv2.VideoCapture(CAMERA_ID)
        if not cap or not cap.isOpened():
            cap = cv2.VideoCapture(CAMERA_ID, cv2.CAP_DSHOW)
        if not cap or not cap.isOpened():
            print("[WARN] No webcam detected — running with mouse fallback.")
            self.cap = None
            return
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        self.cap = cap

    def _is_fist(self, landmarks) -> bool:
        """
        Detect if the hand is closed (fist) vs open.
        3+ curled fingers = fist.
        """
        fingers = [(8, 6), (12, 10), (16, 14), (20, 18)]
        curled_count = 0
        for tip_idx, pip_idx in fingers:
            tip = landmarks.landmark[tip_idx]
            pip = landmarks.landmark[pip_idx]
            if tip.y > pip.y:
                curled_count += 1

        # Thumb check: thumb tip close to index MCP
        thumb_tip = landmarks.landmark[4]
        index_mcp = landmarks.landmark[5]
        thumb_dist = np.sqrt(
            (thumb_tip.x - index_mcp.x)**2 +
            (thumb_tip.y - index_mcp.y)**2 +
            (thumb_tip.z - index_mcp.z)**2
        )
        if thumb_dist < 0.15:
            curled_count += 1

        return curled_count >= 3

    def update(self) -> Tuple[float, float, bool]:
        """Process one camera frame. Returns (cursor_x, cursor_y, is_grabbing)."""
        if not self._ready or self.cap is None or self.hands is None or self._cv2 is None:
            return (self.cursor_x, self.cursor_y, self.is_grabbing)

        cv2 = self._cv2
        success, frame = self.cap.read()
        if not success:
            return (self.cursor_x, self.cursor_y, self.is_grabbing)

        # Mirror horizontally for natural movement
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)

        if results.multi_hand_landmarks:
            self.hand_detected = True
            landmarks = results.multi_hand_landmarks[0]
            self.is_grabbing = self._is_fist(landmarks)

            # Cursor from palm center (landmark 9)
            palm = landmarks.landmark[9]
            raw_x = palm.x * WINDOW_WIDTH
            raw_y = palm.y * WINDOW_HEIGHT

            # Moving average + exponential smoothing
            self._buffer.append((raw_x, raw_y))
            avg_x = np.mean([p[0] for p in self._buffer])
            avg_y = np.mean([p[1] for p in self._buffer])

            self._smooth_x = self._smooth_x + SMOOTHING_WEIGHT * (avg_x - self._smooth_x)
            self._smooth_y = self._smooth_y + SMOOTHING_WEIGHT * (avg_y - self._smooth_y)

            self.cursor_x = int(self._smooth_x)
            self.cursor_y = int(self._smooth_y)
        else:
            self.hand_detected = False
            self.is_grabbing = False

        return (self.cursor_x, self.cursor_y, self.is_grabbing)

    def release(self):
        self._closing = True
        if self.cap:
            self.cap.release()
            self.cap = None
        if self.hands:
            self.hands.close()
            self.hands = None
