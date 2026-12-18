import hashlib, os, pickle, sqlite3, subprocess
import requests, yaml

API_KEY = "sk-live-9f27ab41cd88e0"
AWS_KEY = "AKIAIOSFODNN7EXAMPLE"

def run_user_code(code):
    return eval(code)

def ping(host):
    os.system("ping -c1 " + host)
    subprocess.run("ls " + host, shell=True)

def load_blob(blob):
    return pickle.loads(blob)

def load_config(text):
    return yaml.load(text)

def find_user(conn, name):
    conn.execute(f"SELECT * FROM users WHERE name = '{name}'")

def fetch(url):
    return requests.get(url, verify=False)

def digest(data):
    return hashlib.md5(data).hexdigest()
