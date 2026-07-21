import secrets
import string
from config import USDT_NSP_RATE


def format_nsp(amount) -> str:
    """Format NSP with 2 decimal places and thousands separator."""
    return f"{float(amount):,.2f}"


def syp_to_nsp(syp: float) -> float:
    """1 ل.س = 100 NSP"""
    return syp * 100


def nsp_to_syp(nsp: float) -> float:
    """100 NSP = 1 ل.س"""
    return nsp / 100


def get_usdt_rate() -> int:
    return USDT_NSP_RATE


def generate_password(length: int = 10) -> str:
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789#@!"
    return "".join(secrets.choice(chars) for _ in range(length))


def generate_username_suffix() -> str:
    return secrets.token_hex(4)[:7]


def validate_custom_username(username: str) -> tuple[bool, str]:
    """Returns (valid, reason)."""
    if not username.isalnum():
        return False, "❌ يجب أن يحتوي الاسم على حروف إنجليزية وأرقام فقط."
    if len(username) < 3 or len(username) > 12:
        return False, "❌ يجب أن يكون طول الاسم بين 3 و 12 حرفاً."
    return True, ""


def build_ichancy_username(base: str) -> str:
    return f"{base.lower()}_{generate_username_suffix()}"


def get_method_name(method: str) -> str:
    names = {
        "shamcash":      "شام كاش",
        "syriatel":      "سيرياتيل كاش",
        "shamcash_usdt": "شام كاش USDT",
        "coinex":        "CoinEx USDT",
    }
    return names.get(method, method)
