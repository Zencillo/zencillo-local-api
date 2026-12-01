class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, *, log_detail=None):
        self.status = status
        self.code = code
        self.message = message
        self.log_detail = log_detail
        super().__init__(code)
