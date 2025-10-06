import json
import sys
import hashlib
import base64
from typing import Tuple
from cryptography.fernet import Fernet

def show():
    """
    asks for master password, reads the file and displays it's contents
    """
    passwords, master_pw = get_passwords(None)
    for account, pw in passwords.items():
        print(f"Account: {account}\nPasswort: {pw}\n")



def new():
    """
    creates a new pair and adds it to the file
    """
    passwords, master_pw = get_passwords(None)
    account: str = ""
    pw: str = ""
    input_: str = "n"

    # ask as long as the answer is not j for ja, or account is empty string or pw is empty string
    while input_ != "j" or not account or not pw:
        account = input("Neuer Account: ")
        pw = input("Neues Passwort: ")
        input_ = input("Sind die Eingaben richtig [j|n]: ")
    
    # add new account to hashmap with the password as value
    passwords[account] = pw
    save_as_encrypted_file(passwords, master_pw)

        
    



def edit():
    ...

def delete():
    ...

def master():
    ...


def main() -> None:
    # mapping from account to password
    passwords: dict[str, str] = {}  # in C++ heisst --> {} <-- das Ding bestimmt HashMap. Wird bestimmt mit new HashMap() erstellt oder so

    i: str = ""
    while True:
        print("Anzeigen, Neu, Bearbeiten, Loeschen, Master, Ende (a|n|b|l|m|e):")
        i = input()
        if i == "a":
            show()
        elif i == "n":
            new()
        elif i == "b":
            edit()
        elif i == "l":
            delete()
        elif i == "m":
            master()
        elif i == "e":
            sys.exit(0)
        else:
            print("Falsche Eingabe.")


def get_passwords(master_password: str | None) -> Tuple[dict[str, str], str]: 
    """
    returns the hashmap with the passwords and the master password
    """
    ensure_file_exists()
    if master_password is None:
        master_password = input("Master password: ")
    passwords = read_encrypted_file(master_password)
    # return passwords + master password or empty passwords + master password
    return (passwords or {}, master_password)

def ensure_file_exists() -> None:
    """creates the file, or just opens and closes it"""
    with open("passwords_encrypted.dat", "a") as f:  # a for append
        ...
    

def save_as_encrypted_file(passwords: dict[str, str], master_password: str) -> None:
    """Takes the passwords hashmap and stores it encoded with the master_password in passwords_encrypted.dat"""
    # convert password to a 32bit len file
    key = password_to_key(master_password)

    # setup fernet for encryption
    fernet = Fernet(key)

    # convert passwords to json and encrypt passwords
    passwsord_json = json.dumps(passwords)
    passwords_as_bytes: bytes = passwsord_json.encode()  # convert passwords hashmap to bytes
    encrypted_data: bytes = fernet.encrypt(passwords_as_bytes)

    # store encrypted passwords
    with open("passwords_encrypted.dat", "wb") as file:  # wb is for opening the file in write and binary mode
        file.write(encrypted_data)


def read_encrypted_file(master_password: str) -> dict[str, str] | None:
    """Reads passwords_encrypted.dat with given master_password"""
    # convert password to a 32bit len file
    key = password_to_key(master_password)

    # setup fernet for encryption
    fernet = Fernet(key)

    # store encrypted passwords
    passwords_as_bytes: bytes
    with open("passwords_encrypted.dat", "rb") as file:  # rb is for opening the file in read and binary mode
        passwords_as_bytes = file.read()
    
    # decrypt passwords
    try: 
        # C++ will take a few extra steps for geting a hashmap from the json
        passwords_json_bytes: bytes = fernet.decrypt(passwords_as_bytes)
        passwords: dict[str, str] = json.loads(passwords_json_bytes)
    except Exception:
        print("Master Passwort ist wahrscheinlich falsch oder es sind keine Passoerter gespeichert")
        return None
    
    return passwords



def password_to_key(password: str) -> bytes:
    """Fernet neets a 32 byte key, not a password. hence get the hash with sha"""
    # sha needs a buffer to read
    buffer: bytes = password.encode()
    # use sha to get the hash of the password which has a fixed length
    digest: bytes = hashlib.sha256(buffer).digest()
    return base64.urlsafe_b64encode(digest)  # convert it to base64



if __name__ == "__main__":
    # C++ fuehrt main() automatisch aus
    main()