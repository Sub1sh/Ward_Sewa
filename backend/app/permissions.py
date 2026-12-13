from fastapi import HTTPException

# Starter-only identity header. Replace with real authentication before deployment.
# Example header: X-Role: ward_admin
# Example header: X-Municipality-Id: 1
# Example header: X-Ward-Id: 2

def require_role(role: str, allowed: set[str]):
    if role not in allowed:
        raise HTTPException(status_code=403, detail="You do not have permission for this action.")

def check_tenant_access(role: str, user_municipality: int | None,
                        user_ward: int | None, municipality_id: int,
                        ward_id: int | None = None):
    if role == "municipality_admin":
        if user_municipality != municipality_id:
            raise HTTPException(status_code=403, detail="Municipality access denied.")
    elif role in {"ward_admin", "ward_staff"}:
        if user_municipality != municipality_id or user_ward != ward_id:
            raise HTTPException(status_code=403, detail="Ward access denied.")
    else:
        raise HTTPException(status_code=403, detail="Staff role required.")
