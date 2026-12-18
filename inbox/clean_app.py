import hashlib, os, sqlite3, subprocess
import requests, yaml

API_KEY = os.environ["API_KEY"]

def find_user(conn, name):
    conn.execute("SELECT * FROM users WHERE name = ?", (name,))

def list_dir(path):
    subprocess.run(["ls", path], check=True)

def load_config(text):
    return yaml.load(text, Loader=yaml.SafeLoader)

def fetch(url):
    return requests.get(url, timeout=10)

def digest(data):
    return hashlib.sha256(data).hexdigest()
