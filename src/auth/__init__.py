"""
Authentication package for ProjectBudgetinator user administration.
"""

from .auth_manager import AuthenticationManager
from .user_manager import UserManager
from .profile_manager import ProfileManager
from .session_manager import SessionManager
from .password_utils import PasswordUtils

__all__ = [
    'AuthenticationManager',
    'UserManager',
    'ProfileManager',
    'SessionManager',
    'PasswordUtils',
    'perform_mfa_if_enabled',
]


def perform_mfa_if_enabled(mfa_secret: str | None) -> bool:
    """Check and perform an MFA challenge when MFA is configured.

    Ph1 passthrough stub: returns ``True`` whether ``mfa_secret`` is
    ``None`` (MFA disabled) or non-``None`` (MFA enabled but not yet
    implemented). Full TOTP/SMS challenge implementation is a Ph2
    deliverable (auth hardening milestone).

    Never raises ``NotImplementedError``.

    Args:
        mfa_secret: The stored MFA secret for the user, or ``None`` if
            MFA is not configured for the account.

    Returns:
        ``True`` if MFA passed or MFA is disabled. In Ph1 this is always
        ``True``.

    Example::

        user_secret = accounts_db.get_mfa_secret(username)
        if not perform_mfa_if_enabled(user_secret):
            raise SecurityError("ERR-0600", "MFA challenge failed.")
    """
    return True  # Ph1 passthrough — full Argon2id/TOTP in Ph2