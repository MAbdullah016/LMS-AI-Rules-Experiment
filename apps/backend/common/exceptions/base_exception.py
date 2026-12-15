class ApplicationException(Exception):
    """
    Base exception for application-level exceptions.

    All module-specific application exceptions should inherit
    from this class.
    """

    def __init__(self, message):
        self.message = message
        super().__init__(message)