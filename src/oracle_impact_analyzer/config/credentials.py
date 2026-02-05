"""Secure credential management using OS keyring."""

import os
from typing import Optional

import keyring
from pydantic import SecretStr


class CredentialManager:
    """Manages Oracle credentials using OS-native secure storage.

    Credentials are stored in the system keyring (Keychain on macOS,
    Windows Credential Manager on Windows, Secret Service on Linux).
    """

    SERVICE_NAME = "oracle-impact-analyzer"

    @classmethod
    def get_password(
        cls,
        username: str,
        connection_name: str = "default"
    ) -> Optional[SecretStr]:
        """Retrieve password from secure storage.

        Priority order:
        1. Environment variable ORACLE_PASSWORD_{CONNECTION_NAME}
        2. Environment variable ORACLE_PASSWORD
        3. OS Keyring

        Args:
            username: Database username
            connection_name: Named connection identifier

        Returns:
            Password as SecretStr if found, None otherwise
        """
        # Priority 1: Connection-specific environment variable
        env_key = f"ORACLE_PASSWORD_{connection_name.upper()}"
        if env_password := os.environ.get(env_key):
            return SecretStr(env_password)

        # Priority 2: Generic environment variable
        if env_password := os.environ.get("ORACLE_PASSWORD"):
            return SecretStr(env_password)

        # Priority 3: OS Keyring
        keyring_key = cls._build_keyring_key(username, connection_name)
        stored_password = keyring.get_password(cls.SERVICE_NAME, keyring_key)

        if stored_password:
            return SecretStr(stored_password)

        return None

    @classmethod
    def store_password(
        cls,
        username: str,
        password: str,
        connection_name: str = "default"
    ) -> None:
        """Store password in secure OS keyring.

        Args:
            username: Database username
            password: Password to store
            connection_name: Named connection identifier
        """
        keyring_key = cls._build_keyring_key(username, connection_name)
        keyring.set_password(cls.SERVICE_NAME, keyring_key, password)

    @classmethod
    def delete_password(
        cls,
        username: str,
        connection_name: str = "default"
    ) -> bool:
        """Remove password from secure storage.

        Args:
            username: Database username
            connection_name: Named connection identifier

        Returns:
            True if password was deleted, False if not found
        """
        keyring_key = cls._build_keyring_key(username, connection_name)
        try:
            keyring.delete_password(cls.SERVICE_NAME, keyring_key)
            return True
        except keyring.errors.PasswordDeleteError:
            return False

    @classmethod
    def has_stored_password(
        cls,
        username: str,
        connection_name: str = "default"
    ) -> bool:
        """Check if a password is stored in the keyring.

        Args:
            username: Database username
            connection_name: Named connection identifier

        Returns:
            True if password exists in keyring
        """
        keyring_key = cls._build_keyring_key(username, connection_name)
        return keyring.get_password(cls.SERVICE_NAME, keyring_key) is not None

    @classmethod
    def _build_keyring_key(cls, username: str, connection_name: str) -> str:
        """Build the keyring key for a user/connection combination."""
        return f"{connection_name}:{username}"
