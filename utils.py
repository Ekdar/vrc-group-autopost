import sys
import os

# ========================
# Logging functions
# ========================
def log_success(message):
    print(f"✅ {message}")

def log_failure(message="Press Enter to continue."):
    print(f"⚠ {message}")

# ========================
# Config file path
# ========================
def get_config_path(filename="config.json"):
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, filename)

# ========================
# session.json file path
# ========================
def get_session_path(filename="session.json"):
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, filename)
