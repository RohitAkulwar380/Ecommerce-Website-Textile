"""
accounts/throttles.py - Custom Throttle for Login Endpoint

WHAT IS A CUSTOM THROTTLE?

DRF's built-in throttles (AnonRateThrottle, UserRateThrottle) apply to
ALL endpoints globally. But we want a STRICTER limit specifically on
the login endpoint to prevent brute force attacks.

We create a ScopedRateThrottle with scope='login' that maps to
the 'login': '5/minute' rate in settings.py.
"""

from rest_framework.throttling import ScopedRateThrottle


class LoginRateThrottle(ScopedRateThrottle):
    """
    Throttle for login attempts — 5 per minute.

    HOW DOES DRF TRACK THROTTLE COUNTS?
    By the client's IP address (for anonymous users) or user ID.
    It stores timestamps of recent requests in Django's cache.

    EXAMPLE:
    - Request 1 at 10:00:00 → allowed (1/5)
    - Request 2 at 10:00:05 → allowed (2/5)
    - Request 3 at 10:00:10 → allowed (3/5)
    - Request 4 at 10:00:15 → allowed (4/5)
    - Request 5 at 10:00:20 → allowed (5/5)
    - Request 6 at 10:00:25 → 429 Too Many Requests!
    - Wait until 10:01:00   → allowed again (counter resets)
    """
    scope = 'login'
    # 'scope' maps to the key in DEFAULT_THROTTLE_RATES:
    #   'login': '5/minute'  (defined in settings.py)
