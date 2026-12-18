class ApplicantErrorList:
    APPLICANT_NOT_FOUND = "Applicant not found."
    APPLICANT_ALREADY_EXISTS = "An applicant profile already exists for this user."
    CNIC_ALREADY_EXISTS = "An applicant with this CNIC already exists."
    EMAIL_ALREADY_EXISTS = "An application with this email already exists."
    MOBILE_ALREADY_EXISTS = (
        "An application with this mobile number already exists."
    )
    NAME_REQUIRED = "Name is required."
    EMAIL_REQUIRED = "A valid email address is required."
    INVALID_EMAIL = "Enter a valid email address."
    INVALID_MOBILE = "Mobile must look like 03XX-XXXXXXX."
    INVALID_APPLICATION_STATUS = "Application status is not supported."
    CNIC_REQUIRED = "A valid CNIC is required."
    INVALID_CNIC = "CNIC format is invalid."
    PROVINCE_REQUIRED = "Province or territory is required."
    INVALID_PROVINCE = "Province or territory is not supported."
    GENDER_REQUIRED = "Gender is required."
    INVALID_GENDER = "Gender is not supported."
    USER_ID_REQUIRED = "User ID is required."
    INVALID_USER_ID = "User ID is invalid."
    REFERENCED_USER_NOT_FOUND = "Referenced user was not found."
    APPLICANTS_NOT_FOUND = "No applicants were found."
    APPLICANT_ID_INVALID_TYPE = "Applicant ID must be an integer."
    INVALID_DISABILITY_DECLARATION = (
        "Disability declaration must be a boolean value."
    )
    SEGMENT_REQUIRED = "Applicant segment is required."
    INVALID_SEGMENT = "Applicant segment is not supported."
    HEARD_ABOUT_REQUIRED = "How you heard about the programme is required."
    INVALID_HEARD_ABOUT = "How you heard about the programme is not supported."
    COURSE_ID_REQUIRED = "Course id is required."
    INVALID_COURSE_ID = "Course id is invalid."
    INVALID_REJECTION_REASON = "Rejection reason is invalid."
    REJECTION_REASON_REQUIRED = "Rejection reason is required."
    APPLICATION_NOT_PENDING = (
        "Only pending applications can be approved or rejected."
    )
    APPLICATION_NOT_APPROVED = (
        "Only approved applications can be linked to a user account."
    )
    APPLICANT_ALREADY_LINKED = (
        "This applicant is already linked to a user account."
    )
    INVALID_APPLICATION_STATUS_FILTER = "Application status filter is not supported."
    APPLICATION_STATUS_UPDATE_FORBIDDEN = (
        "Application status cannot be changed with a full update."
    )
    USER_LINK_UPDATE_FORBIDDEN = (
        "Linking to a user must use the dedicated link workflow."
    )