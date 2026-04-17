import pytest
from unittest.mock import patch


def make_settings_with_key():
    from cryptography.fernet import Fernet
    return Fernet.generate_key().decode()


def test_encrypt_returns_string():
    from backend.services.encryption import encrypt_url
    key = make_settings_with_key()
    with patch("backend.services.encryption.settings") as mock_settings:
        mock_settings.encryption_key = key
        result = encrypt_url("https://api.example.com/run")
    assert isinstance(result, str)
    assert result != "https://api.example.com/run"


def test_decrypt_round_trips():
    from backend.services.encryption import encrypt_url, decrypt_url
    key = make_settings_with_key()
    with patch("backend.services.encryption.settings") as mock_settings:
        mock_settings.encryption_key = key
        original = "https://api.example.com/run"
        encrypted = encrypt_url(original)
        decrypted = decrypt_url(encrypted)
    assert decrypted == original


def test_encrypt_different_each_call():
    """Fernet uses random IV — same plaintext produces different ciphertext."""
    from backend.services.encryption import encrypt_url
    key = make_settings_with_key()
    with patch("backend.services.encryption.settings") as mock_settings:
        mock_settings.encryption_key = key
        url = "https://api.example.com/run"
        a = encrypt_url(url)
        b = encrypt_url(url)
    assert a != b


def test_decrypt_wrong_key_raises():
    from cryptography.fernet import Fernet, InvalidToken
    from backend.services.encryption import encrypt_url, decrypt_url
    key_a = Fernet.generate_key().decode()
    key_b = Fernet.generate_key().decode()

    with patch("backend.services.encryption.settings") as mock_a:
        mock_a.encryption_key = key_a
        encrypted = encrypt_url("https://api.example.com/run")

    with patch("backend.services.encryption.settings") as mock_b:
        mock_b.encryption_key = key_b
        with pytest.raises(InvalidToken):
            decrypt_url(encrypted)
