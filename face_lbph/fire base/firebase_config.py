import firebase_admin
from firebase_admin import credentials, db

cred = credentials.Certificate(
    r"C:\Users\Mahdi Aouadhi\Desktop\ia\computer vison\face_lbph\fire base\firebase_key.json"
)

firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://reconnaissance-facial-cba7f-default-rtdb.firebaseio.com/'
})

print("✅ Connexion Firebase réussie !")
