import cv2
import os
import numpy as np
import json

# --- CONFIG ---
dataset_path = "lbph_dataset"   # Dossier contenant les sous-dossiers (me, achref, etc.)
model_path = "lbph_model.yml"
labels_path = "lbph_labels.json"
# ----------------

recognizer = cv2.face.LBPHFaceRecognizer_create()
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

faces = []
labels = []
label_dict = {}

# 🔸 Attribution automatique des IDs
current_id = 1
print(f"📂 Lecture du dataset dans : {os.path.abspath(dataset_path)}")

for person_name in sorted(os.listdir(dataset_path)):
    person_path = os.path.join(dataset_path, person_name)
    if not os.path.isdir(person_path):
        continue  # ignorer les fichiers qui ne sont pas des dossiers

    print(f"🔹 Lecture des images pour : {person_name} (ID {current_id})")
    label_dict[person_name] = current_id

    for image_name in os.listdir(person_path):
        img_path = os.path.join(person_path, image_name)
        img = cv2.imread(img_path)
        if img is None:
            print(f"⚠️ Impossible de lire {img_path}")
            continue

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        detected_faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        # Si aucun visage détecté, on prend tout le cadre (utile pour dataset déjà rogné)
        if len(detected_faces) == 0:
            faces.append(gray)
            labels.append(current_id)
        else:
            for (x, y, w, h) in detected_faces:
                roi = gray[y:y + h, x:x + w]
                faces.append(roi)
                labels.append(current_id)

    current_id += 1

# Vérification
if len(faces) == 0:
    raise Exception("❌ Aucun visage trouvé dans le dataset.")

# Conversion en numpy array
faces_np = np.array(faces, dtype="object")
labels_np = np.array(labels)

print(f"🧠 Entraînement du modèle sur {len(faces_np)} images...")

recognizer.train(faces_np, labels_np)
recognizer.save(model_path)

# Sauvegarde du mapping label → nom
with open(labels_path, "w") as f:
    json.dump(label_dict, f, indent=4)

print("✅ Entraînement terminé avec succès !")
print(f"📦 Modèle sauvegardé sous : {model_path}")
print(f"📝 Labels sauvegardés sous : {labels_path}")
print(f"🧾 Dictionnaire des labels : {label_dict}")
