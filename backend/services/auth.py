import httpx
from fastapi import HTTPException

from ..config import settings

DISPOSABLE_DOMAINS: frozenset[str] = frozenset({
    "mailinator.com", "tempmail.com", "guerrillamail.com", "throwaway.email",
    "maildrop.cc", "yopmail.com", "sharklasers.com", "guerrillamail.info",
    "spam4.me", "trashmail.com", "dispostable.com", "fakeinbox.com",
    "mailnull.com", "spamgourmet.com", "trashmail.net", "getairmail.com",
})


def is_disposable_email(email: str) -> bool:
    domain = email.split("@")[-1].lower()
    return domain in DISPOSABLE_DOMAINS


async def verify_supabase_token(token: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{settings.supabase_url}/auth/v1/user",
            headers={
                "Authorization": f"Bearer {token}",
                "apikey": settings.supabase_anon_key,
            },
        )
    if response.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    data = response.json()
    return {"sub": data["id"], "email": data["email"]}
