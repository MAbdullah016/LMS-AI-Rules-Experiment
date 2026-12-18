# Activity Actions
ACTION_CREATED = "CREATED"
ACTION_UPDATED = "UPDATED"
ACTION_DEACTIVATED = "DEACTIVATED"
ACTION_ACTIVATED = "ACTIVATED"
ACTION_CANCELLED = "CANCELLED"
ACTION_DELETED = "DELETED"
ACTION_LOGIN = "LOGIN"
ACTION_LOGOUT = "LOGOUT"
ACTION_VALIDATION_FAILED = "VALIDATION_FAILED"


# Activity Modules
MODULE_MAPPING = {
    "users": ("USERS", "user", "a"),
    "branches": ("BRANCHES", "branch", "a"),
    "instructors": ("INSTRUCTORS", "instructor", "an"),
    "classes": ("CLASSES", "class", "a"),
}

MODULE_BY_CODE = {
    code: (code, name, article)
    for code, name, article in MODULE_MAPPING.values()
}

MODULE_AUTH = "AUTH"


# Action Names
ACTION_NAMES = {
    ACTION_CREATED: ("created", "create"),
    ACTION_UPDATED: ("updated", "update"),
    ACTION_DELETED: ("deleted", "delete"),
    ACTION_ACTIVATED: ("activated", "activate"),
    ACTION_DEACTIVATED: ("deactivated", "deactivate"),
    ACTION_CANCELLED: ("cancelled", "cancel"),
    ACTION_LOGIN: ("logged in", "login"),
    ACTION_LOGOUT: ("logged out", "logout"),
    ACTION_VALIDATION_FAILED: ("failed", "perform"),
}

HTTP_METHOD_ACTIONS = {
    "POST": ACTION_CREATED,
    "PUT": ACTION_UPDATED,
    "DELETE": ACTION_DELETED,
}
