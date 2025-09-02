import os
import cv2
import base64
import sqlite3
import numpy as np
from flask import Flask, request, jsonify, render_template
from ultralytics import YOLO
import easyocr

# ==== CONFIG ====
MODEL_PATH = r"F:\RagouPlate\runs\detect\train\weights\best.pt"
DB_PATH = r"F:\RagouPlate\FB\number_plates.db"
NUMBER_PLATE_CLASS_ID = 3  # adjust if different

# ==== INIT ====
app = Flask(__name__, template_folder="templates", static_folder="static")
model = YOLO(MODEL_PATH)
reader = easyocr.Reader(['en'])

# ==== DB SETUP ====
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS plates (
            plate TEXT PRIMARY KEY,
            name TEXT,
            phone TEXT,
            email TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ==== FRONTEND ROUTE ====
@app.route("/")
def index():
    return render_template("index.html")

# ==== DETECTION ROUTE ====
@app.route("/detect", methods=["POST"])
def detect():
    try:
        file = request.files['image']
        np_img = np.frombuffer(file.read(), np.uint8)
        image = cv2.imdecode(np_img, cv2.IMREAD_COLOR)

        results = model(image)
        detected_plate = None

        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                cls_id = int(box.cls[0])
                if cls_id == NUMBER_PLATE_CLASS_ID:
                    plate_crop = image[y1:y2, x1:x2]
                    gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY)
                    enhanced = cv2.adaptiveThreshold(
                        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                        cv2.THRESH_BINARY, 11, 2
                    )
                    ocr_result = reader.readtext(enhanced)
                    if ocr_result:
                        detected_plate = ocr_result[0][1]
                        cv2.putText(image, detected_plate, (x1, y1 - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
                cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)

        # Convert annotated image to Base64
        _, buffer = cv2.imencode('.jpg', image)
        img_base64 = base64.b64encode(buffer).decode('utf-8')

        if detected_plate:
            # Check if plate exists in DB
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT name, phone, email FROM plates WHERE plate=?", (detected_plate,))
            row = cur.fetchone()
            conn.close()

            if row:
                return jsonify({
                    "success": True,
                    "status": "found",
                    "plate": detected_plate,
                    "name": row[0],
                    "phone": row[1],
                    "email": row[2],
                    "image": img_base64
                })
            else:
                return jsonify({
                    "success": True,
                    "status": "not_found",
                    "plate": detected_plate,
                    "image": img_base64
                })
        else:
            return jsonify({
                "success": False,
                "error": "No plate detected",
                "image": img_base64
            })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

# ==== SAVE DETAILS ROUTE ====
@app.route("/save_details", methods=["POST"])
def save_details():
    try:
        data = request.json
        plate = data.get("plate")
        name = data.get("name")
        phone = data.get("phone")
        email = data.get("email")

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            "INSERT OR REPLACE INTO plates (plate, name, phone, email) VALUES (?, ?, ?, ?)",
            (plate, name, phone, email)
        )
        conn.commit()
        conn.close()

        return jsonify({"success": True, "message": "Details saved"})

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

if __name__ == "__main__":
    app.run(debug=True)
