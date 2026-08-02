import re
from datetime import date
from abc import ABC, abstractmethod

class Validator(ABC):
    """Abstract Base Class for validators demonstrating Abstraction."""
    @abstractmethod
    def validate(self, value) -> bool:
        pass

class RegexValidator(Validator):
    """Base class for all Regex-based validations demonstrating Inheritance and Encapsulation."""
    def __init__(self, pattern: str):
        self._pattern = re.compile(pattern)
        
    def validate(self, value) -> bool:
        if not isinstance(value, str):
            return False
        return bool(self._pattern.match(value))

class EmailValidator(RegexValidator):
    def __init__(self):
        super().__init__(r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$')

class PhoneValidator(RegexValidator):
    def __init__(self):
        super().__init__(r'^\d{10}$')

class AadhaarValidator(RegexValidator):
    def __init__(self):
        super().__init__(r'^\d{12}$')

class PanValidator(RegexValidator):
    def __init__(self):
        super().__init__(r'^[A-Z]{5}[0-9]{4}[A-Z]$')

class IfscValidator(RegexValidator):
    def __init__(self):
        # 11 characters: 4 alphabetic characters, 0 (reserved for future use), and 6 alphanumeric characters.
        super().__init__(r'^[A-Z]{4}0[A-Z0-9]{6}$')

class PincodeValidator(RegexValidator):
    def __init__(self):
        super().__init__(r'^\d{6}$')

class AgeValidator(Validator):
    def __init__(self, min_age: int = 18):
        self._min_age = min_age

    def validate(self, dob: date) -> bool:
        if not isinstance(dob, date):
            return False
        return self.compute_age(dob) >= self._min_age

    @staticmethod
    def compute_age(dob: date) -> int:
        if not isinstance(dob, date):
            raise TypeError("dob must be a date object")
        today = date.today()
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

# Instantiate validators for polymorphism and cleaner functional wrappers
_email_validator = EmailValidator()
_phone_validator = PhoneValidator()
_aadhaar_validator = AadhaarValidator()
_pan_validator = PanValidator()
_ifsc_validator = IfscValidator()
_pincode_validator = PincodeValidator()
_age_validator = AgeValidator()

def validate_email(email: str) -> bool:
    return _email_validator.validate(email)

def validate_phone(phone: str) -> bool:
    return _phone_validator.validate(phone)

def validate_aadhaar(aadhaar: str) -> bool:
    return _aadhaar_validator.validate(aadhaar)

def validate_pan(pan: str) -> bool:
    return _pan_validator.validate(pan)

def validate_ifsc(ifsc: str) -> bool:
    return _ifsc_validator.validate(ifsc)

def validate_pincode(pincode: str) -> bool:
    return _pincode_validator.validate(pincode)

def validate_age(dob: date) -> bool:
    return _age_validator.validate(dob)

def compute_age(dob: date) -> int:
    return AgeValidator.compute_age(dob)
