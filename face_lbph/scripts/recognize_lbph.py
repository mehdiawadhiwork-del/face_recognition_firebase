# recognize_lbph_smooth.py
import cv2, os, json, collections, time
import numpy as np

model_path = os.path.join("..", "lbph_model.yml")
labels_path = os.path.join("..", "lbph_labels.json")
threshold_path = os.path.join("..", "threshold.json")
cam_index = 0
image_size = (200,200)

# paramètres de smoothing
WINDOW_SIZE = 6          # nombre de frames à garder dans la fenêtre
MIN_VOTES = 4            # nombre minimal d'accords dans la fenêtre pour accepter une prédiction
USE_AUTO_THRESHOLD = True
MANUAL_THRESHOLD = 70.0  # utilisé si USE_AUTO_THRESHOLD = False

# charger modèle + labels
if not os.path.exists(model_path):
    raise FileNotFoundError("Modèle introuvable. Exécute train_lbph_calibrate.py d'abord.")
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(model_path)

with open(labels_path, "r", encoding="utf-8") as f:
    label_map = json.load(f)  # keys: "0": "me"
id2name = {int(k): v for k, v in label_map.items()}

# charger threshold auto si existe
if USE_AUTO_THRESHOLD and os.path.exists(threshold_path):
    with open(threshold_path, "r", encoding="utf-8") as f:
        th = json.load(f)
    threshold = float(th.get("threshold", MANUAL_THRESHOLD))
else:
    threshold = MANUAL_THRESHOLD

print(f"Threshold utilisé = {threshold:.2f}")

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
cap = cv2.VideoCapture(cam_index)
if not cap.isOpened(): raise RuntimeError("Impossible d'ouvrir la webcam")

# structures pour smoothing par face détectée (on simplifie: on fuse par position)
history = collections.deque(maxlen=WINDOW_SIZE)  # stocke tuples (label_id, confidence, timestamp)

def decide_label_from_window(hist, threshold):
    if len(hist) == 0:
        return "Inconnu", None
    labels = [h[0] for h in hist]
    confs = [h[1] for h in hist]
    # compte des votes
    counts = {}
    for lbl in labels:
        counts[lbl] = counts.get(lbl, 0) + 1
    # choisir label le plus fréquent
    best_lbl = max(counts, key=counts.get)
    votes = counts[best_lbl]
    avg_conf = np.mean([c for (l,c,t) in hist if l==best_lbl]) if votes>0 else float('inf')
    # règle: needs MIN_VOTES votes and avg_conf below threshold
    if votes >= MIN_VOTES and avg_conf < threshold:
        return id2name.get(best_lbl, "Inconnu"), avg_conf
    else:
        return "Inconnu", avg_conf

print("Démarrage reconnaissance — appuie 'q' pour quitter")
while True:
    ret, frame = cap.read()
    if not ret: break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(80,80))

    # pour simplicité, on gère une seule fenêtre d'historique globale (adaptable)
    for (x,y,w,h) in faces:
        face = gray[y:y+h, x:x+w]
        face = cv2.resize(face, image_size)
        # prédiction
        lbl, conf = recognizer.predict(face)
        # stocker dans history
        history.append( (lbl, float(conf), time.time()) )

        name, avg_conf = decide_label_from_window(history, threshold)
        color = (0,255,0) if name != "Inconnu" else (0,0,255)
        cv2.rectangle(frame, (x,y), (x+w, y+h), color, 2)
        txt = f"{name}"
        if avg_conf is not None:
            txt += f" ({int(avg_conf)})"
        cv2.putText(frame, txt, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        # on n'affiche que le premier visage détecté (si tu veux multiples, il faut gérer plusieurs historiques)
        break

    cv2.imshow("Reconnaissance LBPH (smooth)", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
