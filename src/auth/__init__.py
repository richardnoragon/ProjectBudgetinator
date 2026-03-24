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


def perform_mfa_if_enabled(user_id: str) -> bool:  # noqa: EM101
    """Check and perform MFA challenge if MFA is enabled for the given user.

    At M2 this is a passthrough stub that always returns ``True``.
    Full implementation (TOTP challenge, SMS fallback) in M6 (auth hardening
    milestone).

    Args:
        user_id: The identifier of the user attempting to authenticate.

    Returns:
        ``True`` if MFA passed (or is disabled). ``False`` if the challenge
        was cancelled or failed.

    Example::

        if not perform_mfa_if_enabled(current_user.id):
            raise PermissionError("MFA challenge failed.")
    """
    return True  # Stub: MFA not yet implemented (M6)