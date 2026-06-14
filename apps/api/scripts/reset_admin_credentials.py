from pathlib import Path
import getpass
import sys

from app.auth.otp import create_otp_secret, create_provisioning_uri, create_qr_data_uri
from app.auth.passwords import hash_password
from app.config import get_settings
from app.users.models import UserRole
from app.users.store import UserStore


def main() -> int:
    settings = get_settings()
    store = UserStore(settings.users_file)

    username = input("Admin username to reset: ").strip().lower()
    user = store.get_by_username(username)
    if user is None:
        print(f"User not found: {username}", file=sys.stderr)
        return 1

    if user.role != UserRole.ADMIN:
        print(f"User is not admin: {username}", file=sys.stderr)
        return 1

    password = getpass.getpass("New admin password: ")
    confirm = getpass.getpass("Confirm password: ")
    if password != confirm:
        print("Passwords do not match.", file=sys.stderr)
        return 1

    if len(password) < 12:
        print("Password must contain at least 12 characters.", file=sys.stderr)
        return 1

    otp_secret = create_otp_secret()
    store.update_password(user.id, hash_password(password))
    store.update_otp_secret(user.id, otp_secret)

    provisioning_uri = create_provisioning_uri(otp_secret, user.username, settings.otp_issuer_name)

    print("")
    print("Admin credentials reset.")
    print(f"Username: {user.username}")
    print(f"OTP secret: {otp_secret}")
    print(f"OTP URI: {provisioning_uri}")
    print("")
    print("Open this data URI in a browser if you want to display the QR code:")
    print(create_qr_data_uri(provisioning_uri))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
