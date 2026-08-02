class MaverickBankException(Exception):
    pass


class OperationCancelled(MaverickBankException):
    pass


class AuthenticationException(MaverickBankException):
    pass


class AuthorizationException(MaverickBankException):
    pass


class ValidationException(MaverickBankException):
    pass


class NotFoundException(MaverickBankException):
    pass


class ConflictException(MaverickBankException):
    pass


class InsufficientBalanceException(MaverickBankException):
    pass
