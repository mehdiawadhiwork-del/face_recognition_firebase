import cv2
import os

# --- CONFIG ---
person_name = "me"       # nom de la personne
person_id = 1            # ID fixe pour toi
base_dir = "lbph_dataset"
out_dir = os.path.join(base_dir, person_name)
os.makedirs(out_dir, exist_ok=True)
cam_index = 0            # changer si ta caméra n'est pas 0
# ----------------

print(f"📁 Les images seront enregistrées ici : {os.path.abspath(out_dir)}")

# Ouvre la caméra
cap = cv2.VideoCapture(cam_index)
if not cap.isOpened():
    raise RuntimeError(f"❌ Impossible d'ouvrir la caméra index {cam_index}")

# Charge le détecteur de visages Haar
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

count = 0
print("🎥 Appuie sur 'c' pour capturer une image, 'q' pour quitter.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠️ Erreur de lecture de la caméra.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(80,80))

    # Affiche un rectangle sur le visage détecté
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
        break

    cv2.putText(frame, f"Saved: {count}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.imshow("Capture - appuie 'c' pour capturer", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord('c'):
        if len(faces) == 0:
            print("⚠️ Aucun visage détecté — rapproche-toi.")
            continue

        x, y, w, h = faces[0]
        face_img = gray[y:y+h, x:x+w]
        face_img = cv2.resize(face_img, (200, 200))

        filename = os.path.join(out_dir, f"{count}_{person_name}_{person_id}.png")
        cv2.imwrite(filename, face_img)
        count += 1
        print(f"✅ Image enregistrée : {filename}")

    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

print(f"🛑 Capture terminée : {count} images enregistrées pour '{person_name}' (ID {person_id})")
