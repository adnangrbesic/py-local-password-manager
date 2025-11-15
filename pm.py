import json
import os
from cryptography.fernet import Fernet
import bcrypt
from getpass import getpass

VAULT_FILE = "vault.dat"
MASTER_FILE = "master.key"
KEY_FILE ="key.key"
VAULT_FILE: "vault.dat"

def create_password():
    print("Create your password (If you lose it you lose your passwords)")
    passw = input("> ").encode()

    hashed=bcrypt.hashpw(passw, bcrypt.gensalt())

    with open(MASTER_FILE, "wb") as f:
        f.write(hashed)

    print ("Password saved")

def verify_password():
    if not os.path.exists(MASTER_FILE):
        create_password()

    with open(MASTER_FILE, "rb") as f:
        stored_hashed = f.read()

    print ("Verify your password")
    passw = getpass("> ").encode()

    if bcrypt.checkpw(passw, stored_hashed):
        print("Password verified")
        return True
    else:
        print("Password not verified")
        return False

def load_key():

    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
    else:
        with open(KEY_FILE, "rb") as f:
            key = f.read()
    return Fernet(key)

def load_vault(fernet):
    if not os.path.isfile(VAULT_FILE):
        return {}

    with open(VAULT_FILE, "rb") as f:
        encrypted_data = f.read()

    if not  encrypted_data:
        return {}

    decrypted = fernet.decrypt(encrypted_data)
    return json.loads(decrypted.decode())

def save_vault(fernet, vault):
    data = json.dumps(vault).encode()
    encrypted = fernet.encrypt(data)

    with open(VAULT_FILE, "wb") as f:
        f.write(encrypted)

def main():
    if not verify_password():
        return
    print("=== HP OMEN PW STASH ===")
    fernet = load_key()
    vault = load_vault(fernet)

    while True:
        print("\nOdaberi opciju")
        print("1. Add pw")
        print("2. Show pw")
        print("3. Show all apps")
        print("4. Leave")

        choice = input("> ")
        if choice == "1":
            app = input ("App: ")
            username = input ("Username: ")
            password = input ("Password: ")
            vault[app] = {"username": username, "password": password}
            save_vault(fernet, vault)
            print(f"Password for '{app}' is saved.")

        elif choice == "2":
            app = input("Unesi app ")

            if app in vault:
                entry = vault[app]
                username = entry["username"]
                password = entry["password"]
                print (username, password)
            else:
                print ("You didn't save that yet")
        elif choice == "3":
            if not vault:
                print("No apps added yet dummy")
            else:
                print("Saved apps: ")
                for app in vault:
                    print(app)
        elif choice == "4":
            break
        else:
            print("Error, try again.")

if __name__ == "__main__":
    main()

