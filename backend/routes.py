from __future__ import annotations

from pathlib import Path

from flask import Blueprint, current_app, jsonify, request

from .storage import UserStorage
from .validation import validate_user_payload


users_bp = Blueprint("users", __name__)


def get_storage() -> UserStorage:
    storage_path = Path(current_app.config["USER_DATA_FILE"])
    return UserStorage(file_path=str(storage_path))


@users_bp.get("/users")
def list_users():
    """List users with optional search and sorting.
    ---
    tags:
      - Users
    parameters:
      - in: query
        name: search
        type: string
        required: false
        description: Filter users by partial name or email match
      - in: query
        name: sort
        type: string
        required: false
        enum:
          - name
          - email
          - created_at
          - updated_at
        description: Field to sort by
      - in: query
        name: order
        type: string
        required: false
        enum:
          - asc
          - desc
        default: asc
        description: Sort order
    responses:
      200:
        description: User list
        schema:
          type: array
          items:
            type: object
      400:
        description: Invalid query parameters
    """
    search = request.args.get("search")
    sort_by = request.args.get("sort")
    order = request.args.get("order", "asc").lower()

    if order not in {"asc", "desc"}:
        return jsonify({"error": "order must be either asc or desc"}), 400

    users = get_storage().list_users(search=search, sort_by=sort_by, order=order)
    return jsonify(users), 200


@users_bp.get("/users/<string:user_id>")
def get_user(user_id: str):
    """Get a single user by ID.
    ---
    tags:
      - Users
    parameters:
      - in: path
        name: user_id
        type: string
        required: true
        description: User identifier
    responses:
      200:
        description: User details
        schema:
          type: object
      404:
        description: User not found
    """
    user = get_storage().get_user(user_id)
    if not user:
        return jsonify({"error": "user not found"}), 404

    return jsonify(user), 200


@users_bp.post("/users")
def create_user():
    """Create a new user.
    ---
    tags:
      - Users
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - email
          properties:
            name:
              type: string
              example: Alice Johnson
            email:
              type: string
              example: alice@example.com
    responses:
      201:
        description: User created
        schema:
          type: object
      400:
        description: Validation failed
    """
    payload = request.get_json(silent=True) or {}
    errors = validate_user_payload(payload)
    if errors:
        return jsonify({"errors": errors}), 400

    user = get_storage().create_user(
        name=payload["name"].strip(),
        email=payload["email"].strip().lower(),
    )
    return jsonify(user), 201


@users_bp.put("/users/<string:user_id>")
def update_user(user_id: str):
    """Update an existing user.
    ---
    tags:
      - Users
    parameters:
      - in: path
        name: user_id
        type: string
        required: true
        description: User identifier
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - email
          properties:
            name:
              type: string
              example: Alice Smith
            email:
              type: string
              example: alice.smith@example.com
    responses:
      200:
        description: User updated
        schema:
          type: object
      400:
        description: Validation failed
      404:
        description: User not found
    """
    payload = request.get_json(silent=True) or {}
    errors = validate_user_payload(payload)
    if errors:
        return jsonify({"errors": errors}), 400

    user = get_storage().update_user(
        user_id=user_id,
        name=payload["name"].strip(),
        email=payload["email"].strip().lower(),
    )
    if not user:
        return jsonify({"error": "user not found"}), 404

    return jsonify(user), 200


@users_bp.delete("/users/<string:user_id>")
def delete_user(user_id: str):
    """Delete a user.
    ---
    tags:
      - Users
    parameters:
      - in: path
        name: user_id
        type: string
        required: true
        description: User identifier
    responses:
      200:
        description: User deleted
      404:
        description: User not found
    """
    deleted = get_storage().delete_user(user_id)
    if not deleted:
        return jsonify({"error": "user not found"}), 404

    return jsonify({"message": "user deleted successfully"}), 200
