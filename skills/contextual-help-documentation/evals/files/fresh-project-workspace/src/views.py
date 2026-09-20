VIEWS = {
    "dashboard": {"title": "My work", "states": ["empty", "ready"]},
    "projects": {
        "title": "Projects",
        "actions": ["Create project", "Filter projects"],
        "states": ["loading", "empty", "ready", "error"],
    },
    "project_detail": {
        "title": "Project details",
        "actions": ["Rename project", "Archive project"],
        "states": ["ready", "archived"],
    },
    "billing": {
        "title": "Billing",
        "actions": ["Update payment method"],
        "required_permission": "billing:manage",
        "states": ["permission-restricted", "ready"],
    },
}
