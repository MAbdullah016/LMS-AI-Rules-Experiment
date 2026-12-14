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
ACTION_PASSWORD_CREATED = "PASSWORD_CREATED"
ACTION_PASSWORD_RESET = "PASSWORD_RESET"


# Activity Modules
MODULE_MAPPING = {
    "users": ("USERS", "user", "a"),
    "branches": ("BRANCHES", "branch", "a"),
    "instructors": ("INSTRUCTORS", "instructor", "an"),
    "classes": ("CLASSES", "class", "a"),
    "user_role": ("USER_ROLE", "user role", "a"),
    "applicants": ("APPLICANTS", "applicant", "an"),
    "user_authentication": ("USER_AUTHENTICATION", "authentication", "an"),
    "registration": ("REGISTRATION", "registration", "a"),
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
    ACTION_PASSWORD_CREATED: ("created a password for", "create"),
    ACTION_PASSWORD_RESET: ("reset the password for", "reset"),
}

HTTP_METHOD_ACTIONS = {
    "POST": ACTION_CREATED,
    "PUT": ACTION_UPDATED,
    "DELETE": ACTION_DELETED,
    
    ("POST", "user_authentication-login"): ACTION_LOGIN,
    ("POST", "user_authentication-logout"): ACTION_LOGOUT,
    ("POST", "user_authentication-create-password"): ACTION_PASSWORD_CREATED,
    ("POST", "user_authentication-reset-password"): ACTION_PASSWORD_RESET,
}