class CourseErrorList:
    COURSE_NOT_AVAILABLE = "Course is not available."
    COURSE_NOT_FOUND = "Course was not found."
    COURSE_ID_INVALID_TYPE = "Course id is invalid."

    TITLE_REQUIRED = "Title is required."
    VENDOR_NAME_REQUIRED = "Vendor name is required."
    INVALID_STATUS = "Course status is invalid."
    ARCHIVED_STATUS_VIA_PUT = (
        "Course status cannot be set to archived via update; use archive."
    )
    COURSE_ALREADY_ARCHIVED = "Course is already archived."
    SORT_ORDER_INVALID_TYPE = "Sort order must be an integer."