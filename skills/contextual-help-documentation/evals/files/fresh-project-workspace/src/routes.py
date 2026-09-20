ROUTES = {
    "dashboard": "/",
    "projects": "/projects",
    "project_detail": "/projects/<project_id>",
    "billing": "/settings/billing",
}

ROUTE_PARENTS = {"project_detail": "projects", "billing": "settings"}
