# autopost.py

import requests
import json
import sys
import time
from utils import log_success, log_failure, get_config_path, get_session_path

# --- Load the config file ---
config_path = get_config_path()

try:
    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)
except FileNotFoundError:
    log_failure(f"Configuration file not found: {config_path}")
    exit(1)

# --- Load the session info ---
session_path = get_session_path()

try:
    with open(session_path, "r", encoding="utf-8") as f:
        session_data = json.load(f)
except FileNotFoundError:
    log_failure("session.json not found! Run save_session.py first.")
    exit(1)

# --- Create the session ---
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Content-Type": "application/json"
})
session.cookies.set("auth", session_data["auth"], domain="vrchat.com")

# --- Set parameters ---
group_id = config["group_id"]

# --- POST data (list of posts) ---
posts = config.get("posts", [])

if not posts:
    log_failure("No post settings (posts) found!")
    sys.exit(1)

for idx, post_config in enumerate(posts, start=1):
    print(f"\n=== Starting post #{idx} ===")

    # --- Get parameters ---
    title = post_config.get("title", "")
    if not title:
        title = input("Enter a title: ")

    text = post_config.get("text", "")
    if not text:
        text = input("Enter the body text: ")

    sendNotification = post_config.get("sendNotification", False)

    visibility = post_config.get("visibility", "")
    if not visibility:
        visibility = input("Who can see the post? (public/group): ")

    role_names_str = post_config.get("role_names", "")
    role_names = [name.strip() for name in role_names_str.split(",") if name.strip()]

    role_ids = []

    # --- For group visibility, handle roleIds ---
    if visibility == "group":
        # GET /groups/{groupId}?includeRoles=true
        group_info_url = f"https://vrchat.com/api/1/groups/{group_id}?includeRoles=true&purpose=other"
        group_response = session.get(group_info_url)

        if group_response.status_code != 200:
            log_failure(f"Failed to get group info! (Status: {group_response.status_code})")
            sys.exit(1)

        group_json = group_response.json()
        roles = group_json.get("roles", [])

        if role_names:
            log_success(f"Looking up roleIds for these roleNames: {role_names}")
            for role in roles:
                if role["name"] in role_names:
                    role_ids.append(role["id"])

            if not role_ids:
                log_failure("No roleIds found matching the given roleNames!")
                sys.exit(1)
            else:
                log_success(f"Converted roleNames to roleIds: {role_ids}")

    # --- Build the POST data ---
    post_data = {
        "text": text,
        "title": title,
        "imageId": None,
        "sendNotification": sendNotification,
        "roleIds": role_ids,
        "visibility": visibility
    }

    print("POST data to send:", json.dumps(post_data, indent=2, ensure_ascii=False))

    # --- Call the API ---
    response = session.post(
        f"https://vrchat.com/api/1/groups/{group_id}/posts",
        json=post_data
    )

    # --- Show the result ---
    print("Status:", response.status_code)
    try:
        print("Response JSON:", response.json())
    except Exception:
        print("Response Text:", response.text)

    if response.status_code in (401, 403):
        log_failure("The session is invalid or expired.")
        print("Fix: run save_session.py again to save a new session.")
    elif response.status_code == 200:
        log_success(f"Post #{idx} succeeded!")
    else:
        log_failure(f"Post #{idx} failed! (Status: {response.status_code})")

print("\n✅ All posts are done! The script will exit in 10 seconds.")
time.sleep(10)
sys.exit()
