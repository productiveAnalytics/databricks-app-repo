## Form validation methods
import re

def is_valid_email(email: str) -> bool:
    """
    Check whether a given string is a valid email address.

    Args:
        email (str): The email address to validate.

    Returns:
        bool: True if the email matches a basic pattern (user@domain.tld), otherwise False.
    """
    # Use a simple regex to match standard email formats.
    # Note: This is a basic check, not RFC-compliant.
    return re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email) is not None


def format_phone(phone: str) -> str:
    """
    Format a 10-digit phone number into the (XXX) XXX-XXXX format.

    Args:
        phone (str): The input phone number as a string, possibly containing non-digit characters.

    Returns:
        str: Formatted phone number if it has 10 digits, otherwise returns the original input.
    """
    # Remove all non-digit characters.
    digits = re.sub(r'\D', '', phone)

    # Return formatted number if valid length, otherwise return original.
    return f'({digits[:3]}) {digits[3:6]}-{digits[6:]}' if len(digits) == 10 else phone


def is_valid_phone(phone: str) -> bool:
    """
    Check whether a phone number contains exactly 10 digits.

    Args:
        phone (str): The phone number to validate.

    Returns:
        bool: True if the phone number has exactly 10 digits, otherwise False.
    """
    # Strip all non-digit characters and verify digit count.
    return len(re.sub(r'\D', '', phone)) == 10
