ROLE_GROUP_PREFIX = "Ravand | "

ROLE_DEFINITIONS = {
    "Director": ["accounts", "products", "equipment", "solutions", "licenses", "services", "software", "pages", "articles", "seo", "settings", "tags", "careers", "contact", "consultations", "audit_logs"],
    "Content Admin": ["products", "equipment", "solutions", "licenses", "services", "software", "pages", "articles", "seo", "tags"],
    "HR Manager": ["careers", "consultations"],
}


def get_role_group_name(role):
    return f"{ROLE_GROUP_PREFIX}{role}"
