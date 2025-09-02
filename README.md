# YOLO License Plate Detector (Flask)

## Setup
1. Create virtualenv and activate:
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate

2. Install dependencies:
   pip install -r requirements.txt
   # For GPU, install appropriate torch wheel per PyTorch instructions.

3. Put your YOLO .pt in `model/number_plate_model.pt` (or update MODEL_PATH in app.py)

4. Run:
   python app.py

5. Open http://127.0.0.1:5000
