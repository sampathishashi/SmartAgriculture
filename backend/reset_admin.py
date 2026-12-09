"""Explicitly update the existing admin credentials in MongoDB."""

import argparse
import os

import bcrypt
from pymongo import MongoClient
from pymongo.collection import Collection


def reset_admin(users: Collection, email: str, password: str) -> None:
    email = email.strip().lower()
    if "@" not in email:
        raise ValueError("ADMIN_EMAIL must be a valid email address")
    if len(password) < 12:
        raise ValueError("ADMIN_PASSWORD must be at least 12 characters long")

    admins = list(users.find({"role": "admin"}, {"_id": 1}))
    if not admins:
        raise ValueError(
            "No admin account exists; start the backend with ADMIN_EMAIL and "
            "ADMIN_PASSWORD to create the initial admin"
        )
    if len(admins) != 1:
        raise ValueError(
            f"Expected exactly one admin account, found {len(admins)}; "
            "resolve duplicate admins before resetting credentials"
        )

    admin_id = admins[0]["_id"]
    email_owner = users.find_one(
        {"email": email, "_id": {"$ne": admin_id}},
        {"_id": 1},
    )
    if email_owner:
        raise ValueError("ADMIN_EMAIL is already used by another account")

    result = users.update_one(
        {"_id": admin_id, "role": "admin"},
        {
            "$set": {
                "email": email,
                "password": bcrypt.hashpw(
                    password.encode("utf-8"),
                    bcrypt.gensalt(),
                ).decode("ascii"),
            }
        },
    )
    if result.matched_count != 1:
        raise RuntimeError("The admin account changed during credential reset")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Reset the existing admin email and password in MongoDB."
    )
    parser.add_argument(
        "--confirm",
        action="store_true",
        help="confirm that the existing admin credentials should be replaced",
    )
    args = parser.parse_args()
    if not args.confirm:
        parser.error("no changes made; rerun with --confirm")

    mongo_url = os.getenv("MONGO_URL")
    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")
    if not mongo_url:
        parser.error("MONGO_URL is required; no changes made")
    if not admin_email or not admin_password:
        parser.error("set ADMIN_EMAIL and ADMIN_PASSWORD; no changes made")

    client = MongoClient(mongo_url, serverSelectionTimeoutMS=5000)
    try:
        client.admin.command("ping")
        try:
            reset_admin(
                client["smart_agriculture"]["users"],
                admin_email,
                admin_password,
            )
        except ValueError as error:
            parser.error(str(error))
    finally:
        client.close()

    print(f"Admin credentials updated for {admin_email.strip().lower()}.")
    print("The password was not displayed.")


if __name__ == "__main__":
    main()
