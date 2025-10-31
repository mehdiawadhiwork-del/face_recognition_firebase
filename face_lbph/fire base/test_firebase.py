from firebase_config import db
import datetime

# Référence vers le nœud "users"
ref = db.reference("users")

# 🔸 Données des utilisateurs
users_data = {
    "1": {
        "id": 1,
        "nom": "Achref",
        "prenom": "Militi",
        "status": "inconnu",
        "date_insertion": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    },
    "2": {
        "id": 2,
        "nom": "Mehdi",
        "prenom": "Aouadhi",
        "status": "inconnu",
        "date_insertion": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
}

# 🔹 Insertion dans Firebase
for key, data in users_data.items():
    ref.child(key).set(data)
    print(f"✅ Données insérées pour l'utilisateur ID {key} ({data['nom']} {data['prenom']})")

# 🔹 Lecture pour vérification
users = ref.get()

print("\n📦 Données actuelles dans Firebase :")
for key, value in users.items():
    print(f"{key}: {value}")
