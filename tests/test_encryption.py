import pytest
from unittest.mock import patch


def make_settings_with_key():
    from cryptography.fernet import Fernet
    return Fernet.generate_key().decode()


def test_encrypt_returns_string():
    key = make_settings_with_key()
    with patch("backend.services.encryption.settings") as mock_settings:
        mock_settings.encryption_key = key
        from backend.services.encryption import encrypt_url
        result = encrypt_url("https://api.example.com/run")
    assert isinstance(result, str)
    assert result != "https://api.example.com/run"


def test_decrypt_round_trips():
    key = make_settings_with_key()
    with patch("backend.services.encryption.settings") as mock_settings:
        mock_settings.encryption_key = key
        from backend.services.encryption import encrypt_url, decrypt_url
        original = "https://api.example.com/run"
        encrypted = encrypt_url(original)
        decrypted = decrypt_url(encrypted)
    assert decrypted == original


def test_encrypt_different_each_call():
    """Fernet uses random IV — same plaintext produces different ciphertext."""
    key = make_settings_with_key()
    with patch("backend.services.encryption.settings") as mock_settings:
        mock_settings.encryption_key = key
        from backend.services.encryption import encrypt_url
        url = "https://api.example.com/run"
        a = encrypt_url(url)
        b = encrypt_url(url)
    assert a != b


def test_decrypt_wrong_key_raises():
    from cryptography.fernet import Fernet, InvalidToken
    key_a = Fernet.generate_key().decode()
    key_b = Fernet.generate_key().decode()
    with patch("backend.services.encryption.settings") as mock_settings:
        mock_settings.encryption_key = key_a
        from backend.services.encryption import encrypt_url
        encrypted = encrypt_url("https://api.example.com/run")

    with patch("backend.services.encryption.settings") as mock_settings:
        mock_settings.encryption_key = key_b
        import importlib
        import backend.services.encryption as enc_mod
        importlib.reload(enc_mod)
        with pytest.raises((InvalidToken, Exception)):
            enc_mod.decrypt_url(encrypted)
