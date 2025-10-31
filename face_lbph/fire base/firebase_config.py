"""Firebase initialization helper.

This module intentionally does NOT hardcode a path to the service-account JSON.
Put your real `firebase_key.json` outside the repository (for example in
`~/.face_lbph/firebase_key.json`) and set the environment variable
`FIREBASE_KEY_PATH` to point to it. Also add that path/filename to `.gitignore`.

If the key is missing, the code raises a clear FileNotFoundError instead of
including secrets in the repository.
"""

import os
from pathlib import Path
import firebase_admin
from firebase_admin import credentials, db


def _find_key_path() -> Path:
    """Return the path to the Firebase service account JSON.

    Priority:
    1. FIREBASE_KEY_PATH environment variable (absolute path)
    2. ~/.face_lbph/firebase_key.json (recommended user-level location)
    3. repo root '../firebase_key.json' (fallback but not recommended)
    4. same directory as this file (last resort)
    """
    env = os.environ.get("FIREBASE_KEY_PATH")
    if env:
        return Path(env)

    user_path = Path.home() / ".face_lbph" / "firebase_key.json"
    if user_path.exists():
        return user_path

    repo_root = Path(__file__).resolve().parents[1]
    repo_candidate = repo_root / "firebase_key.json"
    if repo_candidate.exists():
        return repo_candidate

    local_candidate = Path(__file__).resolve().parent / "firebase_key.json"
    if local_candidate.exists():
        return local_candidate

    raise FileNotFoundError(
        "Firebase service account JSON not found.\n"
        "Set the FIREBASE_KEY_PATH environment variable to the absolute path of the file,\n"
        "or place the file at ~/.face_lbph/firebase_key.json.\n"
        "Do NOT commit your service account key to the repository."
    )


try:
    KEY_PATH = _find_key_path()
except FileNotFoundError as e:
    # Re-raise with same message — this makes it obvious to developers what's missing
    raise

cred = credentials.Certificate(str(KEY_PATH))
firebase_admin.initialize_app(cred, {
    "databaseURL": "https://reconnaissance-facial-cba7f-default-rtdb.firebaseio.com/"
})

print(f"✅ Connexion Firebase réussie (clé chargée depuis: {KEY_PATH}) !")
