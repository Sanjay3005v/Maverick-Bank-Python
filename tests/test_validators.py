from datetime import date, timedelta
from utils.validators import (
    validate_email,
    validate_phone,
    validate_aadhaar,
    validate_pan,
    validate_ifsc,
    validate_pincode,
    validate_age,
    compute_age
)


def test_validate_email():
    assert validate_email("user@example.com") is True
    assert validate_email("user.name+tag@sub.domain.co") is True
    assert validate_email("invalid-email") is False
    assert validate_email("invalid@domain") is False


def test_validate_phone():
    assert validate_phone("9876543210") is True
    assert validate_phone("12345") is False
    assert validate_phone("987654321a") is False
    assert validate_phone("98765432100") is False


def test_validate_aadhaar():
    assert validate_aadhaar("123456789012") is True
    assert validate_aadhaar("12345678901") is False
    assert validate_aadhaar("1234567890123") is False
    assert validate_aadhaar("12345678901a") is False


def test_validate_pan():
    assert validate_pan("ABCDE1234F") is True
    assert validate_pan("abcde1234f") is False
    assert validate_pan("ABCD12345F") is False
    assert validate_pan("ABCDE12345") is False


def test_validate_ifsc():
    assert validate_ifsc("MVRK0001001") is True
    assert validate_ifsc("MVRK0001") is False
    assert validate_ifsc(123) is False


def test_validate_pincode():
    assert validate_pincode("400001") is True
    assert validate_pincode("40001") is False
    assert validate_pincode("4000012") is False
    assert validate_pincode("40000a") is False


def test_validate_age():
    eighteen_years_ago = date.today() - timedelta(days=18 * 365.25)
    seventeen_years_ago = date.today() - timedelta(days=17 * 365)
    assert validate_age(eighteen_years_ago) is True
    assert validate_age(seventeen_years_ago) is False


def test_compute_age():
    dob = date.today() - timedelta(days=25 * 365.25)
    assert compute_age(dob) == 25


def test_oop_validators():
    from utils.validators import (
        EmailValidator, PhoneValidator, AadhaarValidator,
        PanValidator, IfscValidator, PincodeValidator, AgeValidator
    )
    
    email_val = EmailValidator()
    phone_val = PhoneValidator()
    aadhaar_val = AadhaarValidator()
    pan_val = PanValidator()
    ifsc_val = IfscValidator()
    pincode_val = PincodeValidator()
    age_val = AgeValidator(18)
    
    # Test Email
    assert email_val.validate("test@example.com") is True
    assert email_val.validate("invalid") is False
    
    # Test Phone
    assert phone_val.validate("9999999999") is True
    assert phone_val.validate("12345") is False
    
    # Test Aadhaar
    assert aadhaar_val.validate("123456789012") is True
    assert aadhaar_val.validate("invalid") is False
    
    # Test PAN
    assert pan_val.validate("ABCDE1234F") is True
    assert pan_val.validate("abcde1234f") is False
    
    # Test IFSC
    assert ifsc_val.validate("MVRK0001001") is True
    assert ifsc_val.validate("MVRK0001") is False
    
    # Test Pincode
    assert pincode_val.validate("123456") is True
    assert pincode_val.validate("12345") is False
    
    # Test Age
    eighteen_years_ago = date.today() - timedelta(days=18 * 365.25)
    assert age_val.validate(eighteen_years_ago) is True
    assert age_val.validate("not-a-date") is False

