ROLE_GROUP_PREFIX = "Ravand | "

ROLE_DEFINITIONS = {
    "Administrator": [
        "products",
        "equipment",
        "solutions",
        "licenses",
        "services",
        "software",
        "pages",
        "seo",
        "settings",
        "tags",
        "careers",
        "contact",
    ],
    "Content Manager": [
        "pages",
        "tags",
    ],
    "Product Manager": [
        "products",
        "equipment",
        "solutions",
        "licenses",
        "services",
        "software",
        "tags",
    ],
    "HR Manager": [
        "careers",
    ],
    "Employer": [
        "careers",
    ],
    "Support Manager": [
        "contact",
    ],
    "SEO Manager": [
        "seo",
    ],
}


def get_role_group_name(role):
    return f"{ROLE_GROUP_PREFIX}{role}"
