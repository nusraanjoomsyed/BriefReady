class AppError(Exception):
    """An error that is safe to show to the frontend."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status
