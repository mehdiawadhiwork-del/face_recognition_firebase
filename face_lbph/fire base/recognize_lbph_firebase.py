import cv2
import os
import numpy as np
import json
from firebase_admin import db
import firebase_config  # ton fichier Firebase (déjà initialisé)

# === 1. Charger le modèle LBPH ===
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("../lbph_model.yml")

# === 2. Charger les labels ===
with open("../lbph_labels.json", "r") as f:
    labels = json.load(f)

# Inverser : {id: nom}
id_to_name = {v: k for k, v in labels.items()}
print("🧾 Labels détectés :", id_to_name)

# === 3. Dictionnaire Firebase (adapter selon ta DB) ===
firebase_users = {
    "achref": "1",
    "me": "2"
}

# === 4. Initialiser la caméra ===
camera = cv2.VideoCapture(0)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

print("🔍 Démarrage de la reconnaissance... (Appuie sur 'q' pour quitter)")

while True:
    ret, frame = camera.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        roi = gray[y:y + h, x:x + w]

        id_, confidence = recognizer.predict(roi)

        if confidence < 60:  # visage reconnu
            name = id_to_name.get(id_, "inconnu")
            color = (0, 255, 0)

            user_id = firebase_users.get(name)

            if user_id:
                ref = db.reference(f"/users/{user_id}")
                user_data = ref.get()

                if user_data:
                    message = f"{user_data['prenom']} {user_data['nom']} reconnu(e)"
                    print("✅", message)
                    ref.update({"status": "reconnu"})
                else:
                    message = f"{name} non trouvé dans Firebase"
                    print("⚠️", message)
            else:
                message = f"{name} non mappé à Firebase"
                print("⚠️", message)

        else:
            name = "Visage inconnu"
            color = (0, 0, 255)
            message = name
            print("🚨", message)

        # Affichage
        cv2.putText(frame, message, (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

    cv2.imshow("Reconnaissance Faciale", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()
