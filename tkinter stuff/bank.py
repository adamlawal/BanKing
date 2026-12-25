"""Accounts, sign-in and transfers, stored as CSV files next to this module."""

import csv
import hashlib
import hmac
import os
import re
import secrets
import uuid
from datetime import datetime
from pathlib import Path

USERS_FILE = Path(__file__).with_name("user_db.csv")
TRANSACTIONS_FILE = Path(__file__).with_name("transaction_db.csv")
USER_FIELDS = ["Username", "Full_name", "Password", "ID", "email", "Type", "Balance"]
TRANSACTION_FIELDS = ["id", "sender", "receiver", "amount", "type", "timestamp"]
USERNAME = re.compile(r"[a-zA-Z0-9_]{3,20}")
OPENING_BALANCE = 50000.00

user_db = {}


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1)
    return f"{salt}${digest.hex()}"


def password_matches(password, stored):
    salt, separator, _ = stored.partition("$")
    return bool(separator) and hmac.compare_digest(hash_password(password, salt), stored)


def save_users_to_csv():
    """Replace the file in one step, so a crash cannot leave it half written."""
    temporary = USERS_FILE.with_suffix(".tmp")
    with open(temporary, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=USER_FIELDS)
        writer.writeheader()
        writer.writerows(user_db.values())
    os.replace(temporary, USERS_FILE)


def load_users_from_csv():
    user_db.clear()
    if not USERS_FILE.exists():
        return
    with open(USERS_FILE, newline="") as file:
        for row in csv.DictReader(file):
            user_db[row["Username"]] = {**row, "Balance": float(row["Balance"])}


def track_transaction(sender, receiver, amount, transaction_type):
    is_new = not TRANSACTIONS_FILE.exists()
    with open(TRANSACTIONS_FILE, "a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=TRANSACTION_FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow({
            "id": str(uuid.uuid4()),
            "sender": sender,
            "receiver": receiver,
            "amount": amount,
            "type": transaction_type,
            "timestamp": datetime.now().isoformat(),
        })


class Users:
    @classmethod
    def signup(cls, username, full_name, password, email, acctype):
        if username in user_db or not USERNAME.fullmatch(username) or not password:
            return False
        user_db[username] = {
            "Username": username,
            "Full_name": full_name,
            "Password": hash_password(password),
            "ID": str(uuid.uuid4()),
            "email": email,
            "Type": acctype,
            "Balance": OPENING_BALANCE,
        }
        save_users_to_csv()
        return True

    @classmethod
    def login(cls, username, password):
        user = user_db.get(username)
        if not user or not password_matches(password, user["Password"]):
            return False
        track_transaction(username, None, None, "Login")
        return True

    @classmethod
    def transfer(cls, sender_username, receiver_username, amount):
        if sender_username == receiver_username:
            return False
        sender, receiver = user_db.get(sender_username), user_db.get(receiver_username)
        if not sender or not receiver or not 0 < amount <= sender["Balance"]:
            return False
        sender["Balance"] = round(sender["Balance"] - amount, 2)
        receiver["Balance"] = round(receiver["Balance"] + amount, 2)
        save_users_to_csv()
        track_transaction(sender_username, receiver_username, amount, "Transfer")
        return True
