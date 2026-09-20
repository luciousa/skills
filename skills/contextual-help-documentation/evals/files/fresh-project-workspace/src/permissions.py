ROLE_PERMISSIONS = {
    "member": {"projects:view"},
    "administrator": {"projects:view", "billing:view", "billing:manage"},
}


def can_access(role: str, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, set())
