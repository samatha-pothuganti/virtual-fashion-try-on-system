import os
import cv2
import numpy as np
import mediapipe as mp
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
OUTPUT_PATH = "static/output.jpg"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# -------------------- PROCESS IMAGE FUNCTION --------------------

def process_image(image_path):
    mp_pose = mp.solutions.pose
    pose = mp_pose.Pose(static_image_mode=True)

    image = cv2.imread(image_path)

    if image is None:
        print("Uploaded image not found")
        return image_path

    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = pose.process(image_rgb)

    if not results.pose_landmarks:
        print("No pose detected")
        return image_path

    h, w, _ = image.shape

    # Get shoulder landmarks
    left_shoulder = results.pose_landmarks.landmark[mp_pose.PoseLandmark.LEFT_SHOULDER]
    right_shoulder = results.pose_landmarks.landmark[mp_pose.PoseLandmark.RIGHT_SHOULDER]

    lxs = int(left_shoulder.x * w)
    rxs = int(right_shoulder.x * w)
    ys = int(left_shoulder.y * h)

    shoulder_width = abs(rxs - lxs)

    # Load dress image
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    dress_path = os.path.join(BASE_DIR, "static", "dress.png")

    dress = cv2.imread(dress_path, cv2.IMREAD_UNCHANGED)

    if dress is None:
        print("Dress image not found")
        return image_path

    dress_h, dress_w, _ = dress.shape

    # Increase scaling for better fit
    scale_ratio = (shoulder_width * 2.2) / dress_w

    new_width = int(dress_w * scale_ratio)
    new_height = int(dress_h * scale_ratio)

    resized_dress = cv2.resize(dress, (new_width, new_height))

    # Center dress
    center_x = (lxs + rxs) // 2
    x_offset = center_x - new_width // 2
    y_offset = ys - int(new_height * 0.15)

    # Boundary safety
    if x_offset < 0:
        x_offset = 0
    if y_offset < 0:
        y_offset = 0

    if y_offset + new_height > h:
        new_height = h - y_offset
        resized_dress = resized_dress[:new_height, :, :]

    if x_offset + new_width > w:
        new_width = w - x_offset
        resized_dress = resized_dress[:, :new_width, :]

    # Overlay using alpha channel
    for c in range(0, 3):
        image[y_offset:y_offset+new_height, x_offset:x_offset+new_width, c] = \
            resized_dress[:, :, c] * (resized_dress[:, :, 3] / 255.0) + \
            image[y_offset:y_offset+new_height, x_offset:x_offset+new_width, c] * \
            (1.0 - resized_dress[:, :, 3] / 255.0)

    cv2.imwrite(OUTPUT_PATH, image)

    return OUTPUT_PATH


# -------------------- ROUTES --------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    if "image" not in request.files:
        return redirect(url_for("home"))

    file = request.files["image"]

    if file.filename == "":
        return redirect(url_for("home"))

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    output_path = process_image(filepath)

    return render_template("index.html", output_image=output_path)


# -------------------- RUN APP --------------------

if __name__ == "__main__":
    app.run(debug=True)
