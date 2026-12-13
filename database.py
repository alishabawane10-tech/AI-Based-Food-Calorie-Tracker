import os
import sqlite3
import bcrypt
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI", "").strip()

USE_MONGO = False
db = None

if MONGO_URI and "mongodb" in MONGO_URI:
    try:
        from pymongo import MongoClient
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
        client.server_info()
        db = client["ai_calorie_tracker"]
        USE_MONGO = True
    except Exception:
        USE_MONGO = False


def get_sqlite_conn():
    conn = sqlite3.connect("tracker_local.db", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    if not USE_MONGO:
        conn = get_sqlite_conn()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                email TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                password_hash BLOB NOT NULL,
                height_cm REAL DEFAULT 170.0,
                weight_kg REAL DEFAULT 65.0,
                age INTEGER DEFAULT 24,
                gender TEXT DEFAULT 'Male',
                exercise_level TEXT DEFAULT 'Moderately Active (Exercise 3-5 days/week)',
                daily_calorie_goal INTEGER DEFAULT 2200,
                daily_water_goal_l REAL DEFAULT 2.5
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS meal_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_email TEXT NOT NULL,
                food_name TEXT NOT NULL,
                serving_desc TEXT,
                calories REAL,
                protein_g REAL,
                carbs_g REAL,
                fat_g REAL,
                calcium_mg REAL,
                vitamins TEXT,
                logged_date TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS water_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_email TEXT NOT NULL,
                glasses_count INTEGER DEFAULT 0,
                liters_total REAL DEFAULT 0.0,
                date_str TEXT NOT NULL,
                UNIQUE(user_email, date_str)
            )
        """)
        conn.commit()
        conn.close()


init_db()


# --- DATASET LOOKUP (PANDAS) ---
def load_nutrition_dataset() -> pd.DataFrame:
    if os.path.exists("food_dataset.csv"):
        return pd.read_csv("food_dataset.csv")
    return pd.DataFrame()


def search_dataset_food(query: str):
    df = load_nutrition_dataset()
    if df.empty or not query:
        return None
    matches = df[df["food_name"].str.lower().str.contains(query.strip().lower(), na=False)]
    if not matches.empty:
        return matches.iloc[0].to_dict()
    return None


# --- AUTHENTICATION & USER PROFILE ---
def register_user(username: str, email: str, password: str):
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    if USE_MONGO:
        if db.users.find_one({"email": email}):
            return False, "Email already registered."
        db.users.insert_one({
            "username": username,
            "email": email,
            "password_hash": hashed,
            "height_cm": 170.0,
            "weight_kg": 65.0,
            "age": 24,
            "gender": "Male",
            "exercise_level": "Moderately Active (Exercise 3-5 days/week)",
            "daily_calorie_goal": 2200,
            "daily_water_goal_l": 2.5
        })
        return True, "Registration successful!"
    else:
        conn = get_sqlite_conn()
        try:
            conn.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, hashed)
            )
            conn.commit()
            return True, "Registration successful!"
        except sqlite3.IntegrityError:
            return False, "Email already registered."
        finally:
            conn.close()


def login_user(email: str, password: str):
    if USE_MONGO:
        user = db.users.find_one({"email": email})
        if user and bcrypt.checkpw(password.encode("utf-8"), user["password_hash"]):
            user.pop("_id", None)
            return user
        return None
    else:
        conn = get_sqlite_conn()
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()
        if row and bcrypt.checkpw(password.encode("utf-8"), row["password_hash"]):
            return dict(row)
        return None


def update_user_profile(email: str, data: dict):
    if USE_MONGO:
        db.users.update_one({"email": email}, {"$set": data})
    else:
        conn = get_sqlite_conn()
        cols = ", ".join([f"{k} = ?" for k in data.keys()])
        vals = list(data.values()) + [email]
        conn.execute(f"UPDATE users SET {cols} WHERE email = ?", vals)
        conn.commit()
        conn.close()


def get_user(email: str):
    if USE_MONGO:
        user = db.users.find_one({"email": email})
        if user:
            user.pop("_id", None)
        return user
    else:
        conn = get_sqlite_conn()
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()
        return dict(row) if row else None


# --- MEAL LOGS ---
def save_meal_log(user_email, food_name, serving_desc, calories, protein, carbs, fat, calcium, vitamins):
    today = datetime.now().strftime("%Y-%m-%d")
    record = {
        "user_email": user_email,
        "food_name": food_name,
        "serving_desc": serving_desc,
        "calories": float(calories),
        "protein_g": float(protein),
        "carbs_g": float(carbs),
        "fat_g": float(fat),
        "calcium_mg": float(calcium),
        "vitamins": str(vitamins),
        "logged_date": today
    }
    if USE_MONGO:
        db.meal_logs.insert_one(record)
    else:
        conn = get_sqlite_conn()
        conn.execute("""
            INSERT INTO meal_logs (
                user_email, food_name, serving_desc, calories, protein_g, carbs_g, fat_g, calcium_mg, vitamins, logged_date
            ) VALUES (
                :user_email, :food_name, :serving_desc, :calories, :protein_g, :carbs_g, :fat_g, :calcium_mg, :vitamins, :logged_date
            )
        """, record)
        conn.commit()
        conn.close()


def get_today_meals(user_email: str):
    today = datetime.now().strftime("%Y-%m-%d")
    if USE_MONGO:
        return list(db.meal_logs.find({"user_email": user_email, "logged_date": today}, {"_id": 0}))
    else:
        conn = get_sqlite_conn()
        rows = conn.execute(
            "SELECT * FROM meal_logs WHERE user_email = ? AND logged_date = ?",
            (user_email, today)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]


# --- WATER LOGS ---
def get_water_today(user_email: str):
    today = datetime.now().strftime("%Y-%m-%d")
    if USE_MONGO:
        doc = db.water_logs.find_one({"user_email": user_email, "date_str": today}, {"_id": 0})
        return doc if doc else {"glasses_count": 0, "liters_total": 0.0}
    else:
        conn = get_sqlite_conn()
        row = conn.execute(
            "SELECT glasses_count, liters_total FROM water_logs WHERE user_email = ? AND date_str = ?",
            (user_email, today)
        ).fetchone()
        conn.close()
        return dict(row) if row else {"glasses_count": 0, "liters_total": 0.0}


def update_water_today(user_email: str, delta_glasses: int):
    today = datetime.now().strftime("%Y-%m-%d")
    current = get_water_today(user_email)
    new_glasses = max(0, current["glasses_count"] + delta_glasses)
    new_liters = round(new_glasses * 0.25, 2)

    if USE_MONGO:
        db.water_logs.update_one(
            {"user_email": user_email, "date_str": today},
            {"$set": {"glasses_count": new_glasses, "liters_total": new_liters}},
            upsert=True
        )
    else:
        conn = get_sqlite_conn()
        conn.execute("""
            INSERT INTO water_logs (user_email, glasses_count, liters_total, date_str)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_email, date_str) DO UPDATE SET
            glasses_count = excluded.glasses_count,
            liters_total = excluded.liters_total
        """, (user_email, new_glasses, new_liters, today))
        conn.commit()
        conn.close()
    return new_glasses, new_liters