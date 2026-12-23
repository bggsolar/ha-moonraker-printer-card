"""Failure detection with the Obico model. Runs in a process of its own, so that ending it frees the memory."""

from __future__ import annotations

import io
import os
from multiprocessing.connection import Connection

import numpy as np
from PIL import Image

# ONNX Runtime reports its use to Microsoft unless this is set before it is loaded
os.environ["ORT_DISABLE_TELEMETRY"] = "1"

import onnxruntime  # noqa: E402

MODEL = os.environ.get("MODEL", "/model.onnx")
THREADS = 2
MIN_CONFIDENCE = 0.08
MAX_OVERLAP = 0.45
MAX_PIXELS = 40_000_000

_session: onnxruntime.InferenceSession | None = None


class BadPicture(Exception):
    """The picture cannot be read."""


def serve(pipe: Connection) -> None:
    """Answer pictures with (error, places) until the other end is gone."""
    load()
    while True:
        try:
            picture = pipe.recv_bytes()
        except EOFError:
            return
        try:
            pipe.send((None, detect(picture)))
        except BadPicture as err:
            pipe.send((str(err), []))


def load() -> None:
    """Load the model."""
    global _session
    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = THREADS
    options.inter_op_num_threads = 1
    # Do not keep a core busy between two pictures
    options.add_session_config_entry("session.intra_op.allow_spinning", "0")
    _session = onnxruntime.InferenceSession(MODEL, options, providers=["CPUExecutionProvider"])


def detect(picture: bytes) -> list[dict[str, object]]:
    """Suspicious places as confidence and box (left, top, right, bottom; 0 to 1), best first."""
    model_input = _session.get_inputs()[0]
    height, width = model_input.shape[2:]
    try:
        with Image.open(io.BytesIO(picture), formats=("JPEG", "PNG")) as image:
            if image.width * image.height > MAX_PIXELS:
                raise BadPicture("too large")
            pixels = np.asarray(image.convert("RGB").resize((width, height), Image.Resampling.BILINEAR))
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as err:
        raise BadPicture(type(err).__name__) from err
    data = pixels.transpose(2, 0, 1)[None].astype(np.float32) / 255
    boxes, confidences = _session.run(None, {model_input.name: data})[:2]
    return best(boxes.reshape(-1, 4), confidences.reshape(len(boxes.reshape(-1, 4)), -1).max(axis=1))


def best(boxes: np.ndarray, confidences: np.ndarray) -> list[dict[str, object]]:
    """Drop weak boxes and those that mostly cover a better one."""
    strong = confidences > MIN_CONFIDENCE
    boxes, confidences = np.clip(boxes[strong], 0, 1), confidences[strong]
    areas = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    left = np.argsort(-confidences)
    found = []
    while left.size:
        first, rest = left[0], left[1:]
        found.append({
            "confidence": round(float(confidences[first]), 3),
            "box": [round(float(value), 3) for value in boxes[first]],
        })
        size = np.clip(
            np.minimum(boxes[first, 2:], boxes[rest, 2:]) - np.maximum(boxes[first, :2], boxes[rest, :2]), 0, None)
        shared = size[:, 0] * size[:, 1]
        left = rest[shared <= MAX_OVERLAP * (areas[first] + areas[rest] - shared)]
    return found
