import cv2
import os
import numpy as np
import json

# === 1. Chemins ===
DATASET_DIR = os.path.join(os.getcwd(), "lbph_dataset")  # dossier global
MODEL_PATH = os.path.join(os.getcwd(), "lbph_model.yml")
LABELS_PATH = os.path.join(os.getcwd(), "lbph_labels.json")

# === 2. Charger ou créer le dictionnaire de labels ===
if os.path.exists(LABELS_PATH):
    with open(LABELS_PATH, "r") as f:
        labels = json.load(f)
else:
    labels = {}

# === 3. Déterminer le nouvel ID ===
if labels:
    new_id = max(labels.values()) + 1
else:
    new_id = 1

# === 4. Demander le nom du nouveau visage ===
person_name = input("👤 Entrez le nom du visage à enregistrer : ").strip().lower()

# === 5. Créer le dossier pour cette personne ===
person_path = os.path.join(DATASET_DIR, person_name)
os.makedirs(person_path, exist_ok=True)

# === 6. Initialiser la capture ===
camera = cv2.VideoCapture(0)
if not camera.isOpened():
    raise RuntimeError("❌ Impossible d'ouvrir la caméra")

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

print(f"✅ Nouveau visage ajouté : {person_name} → ID {new_id}")
print(f"📁 Les images seront enregistrées dans : {person_path}")
print("🎥 Appuie sur 'c' pour capturer une image, 'q' pour quitter.")

count = 0
while True:
    ret, frame = camera.read()
    if not ret:
        print("⚠️ Erreur de lecture de la caméra.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(80, 80))

    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
        break

    cv2.putText(frame, f"{person_name} - {count}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.imshow("Capture visage", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('c'):
        if len(faces) == 0:
            print("⚠️ Aucun visage détecté — rapproche-toi.")
            continue
        x, y, w, h = faces[0]
        face_img = gray[y:y + h, x:x + w]
        face_img = cv2.resize(face_img, (200, 200))
        filename = os.path.join(person_path, f"{count}_{person_name}.png")
        cv2.imwrite(filename, face_img)
        count += 1
        print("✅ Image enregistrée :", filename)
    elif key == ord('q') or count >= 50:
        break

camera.release()
cv2.destroyAllWindows()
print("🛑 Capture terminée.")
print(f"✅ {count} images enregistrées pour {person_name} (ID: {new_id})")

# === 7. Mettre à jour les labels ===
labels[person_name] = new_id
with open(LABELS_PATH, "w") as f:
    json.dump(labels, f)
print(f"✅ Label ajouté : {person_name} → ID {new_id}")

# === 8. Réentraîner le modèle LBPH ===
faces = []
ids = []

for name, id_ in labels.items():
    person_dir = os.path.join(DATASET_DIR, name)
    for file in os.listdir(person_dir):
        img_path = os.path.join(person_dir, file)
        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if img is not None:
            faces.append(img)
            ids.append(id_)

if len(faces) > 0:
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(faces, np.array(ids))
    recognizer.save(MODEL_PATH)
    print("✅ Modèle LBPH réentraîné et sauvegardé avec succès !")
else:
    print("⚠️ Aucune image trouvée pour l'entraînement.")
