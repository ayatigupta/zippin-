# main.py
import cv2
import numpy as np
import easyocr
import os
import csv
from datetime import datetime
from driver_info import show_driver_info

DRIVERS_CSV = "drivers.csv"
LOG_CSV = "log.csv"

def load_drivers(csv_file=DRIVERS_CSV):
    drivers = {}
    if os.path.exists(csv_file):
        with open(csv_file, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for r in reader:
                plate = r.get("Plate","").strip().upper().replace(" ", "")
                if plate:
                    drivers[plate] = {
                        "Name": r.get("Name",""),
                        "Vehicle": r.get("Vehicle","")
                    }
    return drivers

def log_scan(plate, info=None):
    header = ["Time","Plate","Name","Vehicle"]
    row = [datetime.now().strftime("%Y-%m-%d %H:%M:%S"), plate]
    if info:
        row += [info.get("Name",""), info.get("Vehicle","")]
    else:
        row += ["",""]
    write_header = not os.path.exists(LOG_CSV)
    with open(LOG_CSV, "a", newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        if write_header:
            w.writerow(header)
        w.writerow(row)

def clean_plate_text(text):
    return ''.join(filter(str.isalnum, text.upper()))

# -----------------------
drivers = load_drivers()
reader = easyocr.Reader(['en'])
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Cannot open camera")
    exit()

print("Camera started. Press 'q' to quit.")

FRAME_SKIP = 3
frame_count = 0
seen_plates = set()

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_count += 1
    display_frame = frame.copy()
    cv2.putText(display_frame, "ANPR Camera - Detecting vehicles...", (10,30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

    small_frame = cv2.resize(frame, (640, 480))
    gray = cv2.cvtColor(small_frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.bilateralFilter(gray, 11, 17, 17)
    edged = cv2.Canny(blur, 30, 200)
    contours, _ = cv2.findContours(edged.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]

    if frame_count % FRAME_SKIP == 0:
        detected_this_frame = set()
        for c in contours:
            peri = cv2.arcLength(c, True)
            approx = cv2.approxPolyDP(c, 0.018 * peri, True)
            if len(approx) == 4:
                x, y, w, h = cv2.boundingRect(approx)
                if w < 60 or h < 15:
                    continue

                plate_roi = small_frame[y:y+h, x:x+w]
                ocr_result = reader.readtext(plate_roi)
                for _, text, prob in ocr_result:
                    plate_text = clean_plate_text(text)
                    if len(plate_text) >= 6 and plate_text not in seen_plates:
                        detected_this_frame.add(plate_text)

                        # Scale rectangle to original frame
                        scale_x = frame.shape[1] / 640
                        scale_y = frame.shape[0] / 480
                        x_orig = int(x*scale_x)
                        y_orig = int(y*scale_y)
                        w_orig = int(w*scale_x)
                        h_orig = int(h*scale_y)

                        # Draw bounding box
                        cv2.rectangle(display_frame, (x_orig, y_orig),
                                      (x_orig+w_orig, y_orig+h_orig), (0,255,0), 2)
                        cv2.putText(display_frame, plate_text, (x_orig, y_orig-10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)

                        # Lookup driver info
                        info = drivers.get(plate_text)
                        log_scan(plate_text, info)

                        print(f"Detected plate: {plate_text}")
                        if info:
                            print(f"Driver: {info['Name']}, Vehicle: {info['Vehicle']}")
                        else:
                            print("Unknown plate detected")

                        # Show popup
                        show_driver_info(plate_text, info)

        # Update seen plates
        seen_plates.update(detected_this_frame)

    cv2.imshow("ANPR Camera", display_frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("Camera closed. Done.")
