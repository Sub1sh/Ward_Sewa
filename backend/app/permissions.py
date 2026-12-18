
from fastapi import HTTPException, status


# Supported system roles
PLATFORM_ROLES = {"platform_owner"}

MUNICIPALITY_ROLES = {
    "municipality_admin"
}

WARD_ROLES = {
    "ward_admin",
    "ward_staff"
}

ALL_STAFF_ROLES = (
    PLATFORM_ROLES
    | MUNICIPALITY_ROLES
    | WARD_ROLES
)


def require_role(role: str, allowed: set[str]):
    """
    Check whether a user's role is authorized.
    """

    if role not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission for this action."
        )


def check_tenant_access(
    role: str,
    user_municipality: int | None,
    user_ward: int | None,
    municipality_id: int,
    ward_id: int | None = None
):
    """
    Check municipality and ward-level access.
    """

    # Platform owner can access all municipalities.
    if role in PLATFORM_ROLES:
        return True

    # Municipality administrator access.
    if role in MUNICIPALITY_ROLES:
        if user_municipality != municipality_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Municipality access denied."
            )

        return True

    # Ward administrator and staff access.
    if role in WARD_ROLES:
        if (
            user_municipality != municipality_id
            or ward_id is None
            or user_ward != ward_id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Ward access denied."
            )

        return True

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Staff role required."
    )
