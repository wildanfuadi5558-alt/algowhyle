import json
import os
from typing import List
from werkzeug.security import generate_password_hash

DATA_FILE = "data_mahasiswa.json"
USER_FILE = "users.json"

def load_students() -> List[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_students(data: List[dict]) -> None:
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, DATA_FILE)

def load_users() -> List[dict]:
    if not os.path.exists(USER_FILE):
        return []
    try:
        with open(USER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_users(data: List[dict]) -> None:
    tmp = USER_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, USER_FILE)


def ensure_sample_data() -> None:
    if not os.path.exists(USER_FILE):
        demo_users = [
            {"username": "admin", "password": generate_password_hash("admin123")}
        ]
        save_users(demo_users)
    if not os.path.exists(DATA_FILE):
        sample = [
            {"nim":"20230001","nama":"Ahmad Fauzi","kelas":"TI-1A","jurusan":"Teknik Informatika","ipk":3.45},
            {"nim":"20230002","nama":"Siti Aminah","kelas":"TI-1B","jurusan":"Teknik Informatika","ipk":3.75},
            {"nim":"20230003","nama":"Budi Santoso","kelas":"TI-1A","jurusan":"Teknik Informatika","ipk":3.10},
        ]
        save_students(sample)
