"""
iChancy Agent API — mirrors ichancy-api.ts exactly.
Uses requests (sync) — acceptable for a Telegram bot.
"""
import time
import requests
from typing import Optional
from config import ICHANCY_BASE_URL, ICHANCY_AGENT_USERNAME, ICHANCY_AGENT_PASSWORD

_cached_token: Optional[str] = None
_token_expiry: float = 0


def _invalidate_token():
    global _cached_token, _token_expiry
    _cached_token = None
    _token_expiry = 0


def _get_token() -> str:
    global _cached_token, _token_expiry
    if _cached_token and time.time() < _token_expiry:
        return _cached_token

    if not ICHANCY_AGENT_USERNAME or not ICHANCY_AGENT_PASSWORD:
        raise RuntimeError("iChancy credentials missing (ICHANCY_AGENT_USERNAME / ICHANCY_AGENT_PASSWORD)")

    resp = requests.post(
        f"{ICHANCY_BASE_URL}/global/api/UserApi/signin",
        json={"username": ICHANCY_AGENT_USERNAME, "password": ICHANCY_AGENT_PASSWORD},
        timeout=10,
    )
    if not resp.ok:
        raise RuntimeError(f"iChancy signin failed ({resp.status_code}): {resp.text[:200]}")

    data = resp.json()
    token = (
        data.get("token")
        or (data.get("data") or {}).get("token")
        or data.get("accessToken")
        or (data.get("data") or {}).get("accessToken")
        or data.get("jwt")
    )
    if not token:
        raise RuntimeError(f"iChancy signin: no token in response: {data}")

    _cached_token = token
    _token_expiry = time.time() + 50 * 60  # 50 minutes
    return token


def _api_post(path: str, body: dict) -> dict:
    token = _get_token()

    def do_req(t):
        return requests.post(
            f"{ICHANCY_BASE_URL}{path}",
            json=body,
            headers={"Authorization": f"Bearer {t}", "Content-Type": "application/json"},
            timeout=10,
        )

    resp = do_req(token)
    if resp.status_code == 401:
        _invalidate_token()
        token2 = _get_token()
        resp = do_req(token2)

    if not resp.ok:
        raise RuntimeError(f"iChancy {path} failed ({resp.status_code}): {resp.text[:300]}")

    return resp.json()


def register_player(username: str, password: str) -> dict:
    """Register player. Returns {'player_id': str|None, 'username': str}"""
    data = _api_post("/global/api/UserApi/registerPlayer", {"username": username, "password": password})
    inner = data.get("data") or data
    if isinstance(inner, list):
        inner = inner[0] if inner else {}
    player_id = (
        inner.get("playerId")
        or inner.get("id")
        or inner.get("userId")
        or inner.get("player_id")
    )
    if player_id is None:
        print(f"[WARN] registerPlayer: no player ID in response: {data}")
    return {"player_id": str(player_id) if player_id is not None else None, "username": username}


def get_player_id_by_username(username: str) -> Optional[str]:
    data = _api_post("/global/api/UserApi/getPlayersForCurrentAgent", {})
    players = (
        data.get("players")
        or data.get("data")
        or (data.get("data") or {}).get("players")
        or []
    )
    if isinstance(players, dict):
        players = []
    for p in players:
        if p.get("username") == username or p.get("userName") == username \
                or p.get("login") == username or p.get("name") == username:
            pid = p.get("playerId") or p.get("id") or p.get("userId")
            return str(pid) if pid is not None else None
    return None


def get_player_balance(player_id: str) -> float:
    data = _api_post("/global/api/UserApi/getPlayerBalanceById", {"playerId": player_id})
    inner = data.get("data") or data
    bal = inner.get("balance") or inner.get("amount") or 0
    return float(bal)


def deposit_to_player(player_id: str, amount: float) -> None:
    _api_post("/global/api/UserApi/depositToPlayer", {"playerId": player_id, "amount": amount})


def withdraw_from_player(player_id: str, amount: float) -> None:
    _api_post("/global/api/UserApi/withdrawFromPlayer", {"playerId": player_id, "amount": amount})
