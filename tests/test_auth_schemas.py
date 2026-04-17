from datetime import datetime, timezone
from uuid import UUID


def test_register_request_valid():
    from backend.schemas.auth import RegisterRequest
    from backend.models.user import UserRole
    req = RegisterRequest(role=UserRole.DEVELOPER, tos_accepted_at=datetime.now(timezone.utc))
    assert req.role == UserRole.DEVELOPER


def test_register_request_invalid_role():
    from backend.schemas.auth import RegisterRequest
    import pytest
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        RegisterRequest(role="SUPERADMIN", tos_accepted_at=datetime.now(timezone.utc))


def test_user_response_from_dict():
    from backend.schemas.auth import UserResponse
    from backend.models.user import UserRole
    import uuid
    data = {
        "id": uuid.uuid4(),
        "email": "dev@example.com",
        "role": UserRole.DEVELOPER,
        "created_at": datetime.now(timezone.utc),
    }
    resp = UserResponse(**data)
    assert resp.email == "dev@example.com"
