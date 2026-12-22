ROLE_GROUP_PREFIX = "Ravand | "

ROLE_DEFINITIONS = {
    "Director": [
        "accounts", "articles", "audit_logs", "careers", "contact", "core",
        "equipment", "licenses", "media_manager", "pages", "products", "seo",
        "services", "settings", "software", "solutions", "tags",
    ],
    "Content Admin": [
        "articles", "equipment", "licenses", "media_manager", "pages",
        "products", "seo", "services", "software", "solutions", "tags",
    ],
    "HR Manager": ["careers", "contact"],
}


def get_role_group_name(role):
    return f"{ROLE_GROUP_PREFIX}{role}"
