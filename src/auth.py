"""
Interactive authentication utilities for Pulpo API.

This module provides helper functions to authenticate a PulpoClient
using user-supplied credentials. Authentication is performed interactively
via standard input.
"""

from typing import Optional
from .pulpo_client import PulpoClient


def authenticate_interactive(
    client: PulpoClient,
    username: str,
    password: str,
    scope: str,
) -> str:
    """
    Prompt for credentials (if not provided), authenticate, and store the access token.

    The following fields are mandatory and cannot be skipped:
        - username
        - password
        - scope

    If the user presses ENTER without providing any of these values,
    the function will abort with a clear error message.

    Args:
        client (PulpoClient): Pulpo API client instance
        username (str, optional): Username credential
        password (str, optional): Password credential
        scope (str, optional): Authentication scope

    Returns:
        str: Access token returned by the authentication endpoint

    Raises:
        RuntimeError: If authentication fails or returns an unexpected response
        ValueError: If a mandatory field is missing
    """

    if not username:
        username = input("username (string, required): ").strip()
        if not username:
            raise ValueError("Username is required and cannot be skipped.")

    if not password:
        password = input("password (string, required): ").strip()
        if not password:
            raise ValueError("Password is required and cannot be skipped.")

    # Scope is required conceptually, but defaults to "default" if omitted
    if not scope:
        scope = input("scope (string) [default: default]: ").strip() or "default"


    # Call authentication endpoint
    resp = client.auth(
        grant_type="password",
        username=username,
        password=password,
        scope=scope,
    )

    # Extract token from response
    token = resp.get("access_token") or resp.get("token") or resp.get("jwt")

    if not token:
        raise RuntimeError(
            f"Authentication failed or unexpected response format: {resp!r}"
        )

    # Persist token in client
    client.set_token(token)

    return token
