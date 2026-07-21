"""
Direct PostgreSQL access via psycopg2.
Tables mirror the Drizzle schema exactly.
"""
import psycopg2
import psycopg2.extras
from config import DATABASE_URL
from typing import Optional, List, Dict, Any


def _conn():
    return psycopg2.connect(DATABASE_URL)


def _exec(sql: str, params=None, fetch: str = "") -> Any:
    """Execute a query. fetch='one'|'all'|'' """
    conn = _conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params)
            result = None
            if fetch == "one":
                row = cur.fetchone()
                result = dict(row) if row else None
            elif fetch == "all":
                result = [dict(r) for r in cur.fetchall()]
            conn.commit()
            return result
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# ─── Users ────────────────────────────────────────────────────────────────────

def get_user(telegram_id: int) -> Optional[Dict]:
    return _exec(
        "SELECT * FROM bot_users WHERE telegram_id = %s",
        (telegram_id,), "one"
    )


def get_user_by_id(user_id: int) -> Optional[Dict]:
    return _exec("SELECT * FROM bot_users WHERE id = %s", (user_id,), "one")


def get_or_create_user(telegram_id: int, username: Optional[str],
                        first_name: str, last_name: Optional[str],
                        referred_by: Optional[int] = None) -> Dict:
    user = get_user(telegram_id)
    if user:
        return user
    new_user = _exec(
        """INSERT INTO bot_users
               (telegram_id, telegram_username, first_name, last_name, referred_by)
           VALUES (%s, %s, %s, %s, %s)
           RETURNING *""",
        (telegram_id, username, first_name, last_name, referred_by), "one"
    )
    # Update referrer's count
    if referred_by:
        _exec(
            "UPDATE bot_users SET referral_count = referral_count + 1 WHERE telegram_id = %s",
            (referred_by,)
        )
    return new_user


def update_user(telegram_id: int, **fields) -> None:
    if not fields:
        return
    sets = ", ".join(f"{k} = %s" for k in fields)
    vals = list(fields.values()) + [telegram_id]
    _exec(f"UPDATE bot_users SET {sets} WHERE telegram_id = %s", vals)


def update_user_by_id(user_id: int, **fields) -> None:
    if not fields:
        return
    sets = ", ".join(f"{k} = %s" for k in fields)
    vals = list(fields.values()) + [user_id]
    _exec(f"UPDATE bot_users SET {sets} WHERE id = %s", vals)


# ─── Transactions ─────────────────────────────────────────────────────────────

def create_transaction(user_id: int, telegram_id: int, tx_type: str,
                        method: str, amount: str, amount_syp: Optional[str] = None,
                        operation_id: Optional[str] = None,
                        account_number: Optional[str] = None) -> Dict:
    return _exec(
        """INSERT INTO bot_transactions
               (user_id, telegram_id, type, method, amount, amount_syp, operation_id, account_number, status)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'pending')
           RETURNING *""",
        (user_id, telegram_id, tx_type, method, amount,
         amount_syp, operation_id, account_number), "one"
    )


def get_transaction(tx_id: int) -> Optional[Dict]:
    return _exec("SELECT * FROM bot_transactions WHERE id = %s", (tx_id,), "one")


def update_transaction(tx_id: int, status: str) -> None:
    _exec("UPDATE bot_transactions SET status = %s WHERE id = %s", (status, tx_id))


def get_user_withdrawals(telegram_id: int, limit: int = 10) -> List[Dict]:
    return _exec(
        """SELECT * FROM bot_transactions
           WHERE telegram_id = %s AND type = 'withdrawal'
           ORDER BY created_at DESC LIMIT %s""",
        (telegram_id, limit), "all"
    )


# ─── iChancy Operations ───────────────────────────────────────────────────────

def create_ichancy_op(user_id: int, telegram_id: int,
                       op_type: str, amount: str, status: str = "completed") -> None:
    _exec(
        """INSERT INTO ichancy_operations (user_id, telegram_id, type, amount, status)
           VALUES (%s, %s, %s, %s, %s)""",
        (user_id, telegram_id, op_type, amount, status)
    )


# ─── Gift Codes ───────────────────────────────────────────────────────────────

def create_gift_code(code: str, amount_nsp: str) -> None:
    _exec(
        "INSERT INTO gift_codes (code, amount_nsp) VALUES (%s, %s)",
        (code, amount_nsp)
    )


def get_gift_code(code: str) -> Optional[Dict]:
    return _exec("SELECT * FROM gift_codes WHERE code = %s", (code,), "one")


def redeem_gift_code(gift_id: int, telegram_id: int) -> None:
    _exec(
        "UPDATE gift_codes SET used_by = %s, used_at = NOW() WHERE id = %s",
        (telegram_id, gift_id)
    )
