class UserErrorList:
    EMAIL_REQUIRED = "A valid email is required."
    EMAIL_TOO_LONG = "Email must be at most 40 characters."
    EMAIL_ALREADY_EXISTS = "A user with this email already exists."
    INVALID_EMAIL_FORMAT = "Email format is invalid."
    EMAIL_NOT_FOUND = "No user found with this email."
    USER_ID_INVALID = "User ID must be a positive integer."
    IS_ACTIVE_INVALID = "Is active must be a boolean value."
    LAST_LOGIN_INVALID = "Last login must be a valid datetime or None."

    CNIC_REQUIRED = "A valid CNIC is required."
    CNIC_NOT_FOUND = "No user found with this CNIC."
    CNIC_ALREADY_EXISTS = "A user with this CNIC already exists."
    INVALID_CNIC_FORMAT = "CNIC format is invalid."

    NAME_REQUIRED = "Name is required."
    NAME_TOO_LONG = "Name must be at most 50 characters."
    INVALID_NAME_FORMAT = "Name format is invalid."

    INVALID_USER_ID = "User ID is invalid."

    PHONE_NUMBER_REQUIRED = "Phone number is required."
    INVALID_PHONE_NUMBER = "Phone number format is invalid."
    
    GENDER_REQUIRED = "Gender is required."
    INVALID_GENDER = "Gender is invalid. Must be 'male', 'female', or 'other'."
    
    ROLE_REQUIRED = "Role is required."
    ROLE_UNRECOGNIZED = "Role is not recognized."
    ROLE_ALREADY_EXISTS = "This role already exists."
    INVALID_ROLE = "Invalid role."
    ROLE_NOT_FOUND = "Role not found."
    ROLES_NOT_FOUND = "Roles not found."
    # Authentication / Admin Portal
    UNAUTHORIZED_ROLE = "This account does not have Admin Portal access."
    ROLE_HAS_USERS = "Cannot delete role. Users are assigned to this role."

    CODE_UNRECOGNIZED = "Code is not recognized."
    CODE_TOO_LONG = "Code must be at most 50 characters."
    CODE_REQUIRED = "Code is required."

    LABEL_TOO_LONG = "Label must be at most 100 characters."
    LABEL_REQUIRED = "Label is required."

    INVALID_PASSWORD_TYPE = "Password type is invalid"
    PASSWORD_REQUIRED = "Password is required."
    PASSWORD_TOO_SHORT = "Password must be at least 8 characters."
    PASSWORD_HAS_SPACES = "Password must not contain spaces."
    PASSWORD_NEEDS_UPPERCASE = "Password must contain an uppercase letter."
    PASSWORD_NEEDS_LOWERCASE = "Password must contain a lowercase letter."
    PASSWORD_MISMATCH = "Password and confirm password do not match."
    PASSWORD_ALREADY_SET = "Password has already been set for this account."
    PASSWORD_NEEDS_DIGIT = "Password must contain a digit."
    PASSWORD_NEEDS_SPECIAL = "Password must contain a special character."
    PASSWORD_RESET_LINK_SENT = "A password reset link has been sent to your email."
    PASSWORD_CREATED_SUCCESS = "Password has been created successfully."
    PASSWORD_RESET_SUCCESS = "Password has been reset successfully."

    USER_NOT_FOUND = "User not found."
    USERS_NOT_FOUND = "No users were found."
    USER_ID_INVALID_TYPE = "User ID must be an integer."
    INVALID_CREDENTIALS = "Email/CNIC or password is incorrect."

    INACTIVE_ACCOUNT = (
        "This account has been deactivated. "
        "Contact your system administrator."
    )
    USER_ALREADY_INACTIVE = "This account is already inactive."

    # Token
    INVALID_REFRESH_TOKEN = "Refresh token is invalid or expired. Please sign in again."
    REFRESH_TOKEN_REQUIRED = "Refresh token is required."

    LOGOUT_SUCCESS = "Signed out."