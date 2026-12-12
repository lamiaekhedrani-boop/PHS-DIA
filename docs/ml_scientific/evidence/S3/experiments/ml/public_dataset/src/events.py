"""Contrat expérimental RBA/Keycloak. Les annotations restent hors événement."""
from collections import Counter, deque
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from ipaddress import ip_address
import json
import math

DAY = 86_400_000
VERSION = "auth-causal-30j-v1"
WINDOWS = (("10min", 600_000), ("1h", 3_600_000), ("24h", DAY), ("30j", 30 * DAY))
HISTORICAL = ("failures_10min", "attempts_10min", "hour", "unusual_ip")
NATIVE = (
    "attempts_10min", "attempts_1h", "attempts_24h", "activity_ratio",
    "failures_10min", "failures_1h", "failures_24h", "failure_rate_10min",
    "consecutive_failures", "historical_failure_rate", "hour", "day_of_week",
    "hour_sin", "hour_cos", "time_since_last_attempt", "hour_deviation",
    "unusual_ip", "ip_frequency", "ip_change", "unique_ips_24h",
    "history_size", "account_activity_days", "missing_subject", "missing_ip",
)
DEVICES = ("desktop", "mobile", "tablet", "bot", "unknown")


@dataclass(frozen=True, slots=True)
class Event:
    time: int
    subject: str | None
    ip: str | None
    success: bool


def boolean(value):
    return {"true": True, "false": False, "1": True, "0": False}[str(value).strip().lower()]


def normalized_ip(value):
    if not value:
        return None
    try:
        address = ip_address(value)
    except ValueError:
        return None
    return str(getattr(address, "ipv4_mapped", None) or address)


def from_rba(row):
    value = row["Login Timestamp"]
    if value.isdigit():
        time = int(value)
        time *= 1000 if time < 100_000_000_000 else 1
    else:
        instant = datetime.fromisoformat(value)
        time = int((instant if instant.tzinfo else instant.replace(tzinfo=timezone.utc)).timestamp() * 1000)
    return Event(time, row["User ID"].strip() or None, normalized_ip(row["IP Address"]),
                 boolean(row["Login Successful"]))


def from_keycloak(row):
    kind = row["type"]
    if kind not in ("LOGIN", "LOGIN_ERROR"):
        raise ValueError(f"Événement hors contrat : {kind}")
    event = Event(int(row["time"]), row.get("userId") or None,
                  normalized_ip(row.get("ipAddress")), kind == "LOGIN")
    fields = ("time", "type", "userId", "ipAddress", "error", "sessionId", "clientId")
    fingerprint = sha256(json.dumps([row.get(key) for key in fields], separators=(",", ":")).encode())
    return str(row.get("id") or fingerprint.hexdigest()), event


class History:
    """État d'un seul utilisateur. Appeler features puis append pour chaque groupe d'égalité temporelle."""

    def __init__(self):
        self.windows = {name: deque() for name, _ in WINDOWS}
        self.failures = Counter()
        self.ips_24h = Counter()
        self.ips_success = Counter()
        self.hour_sum = 0
        self.last = None
        self.streak = 0
        self.subject = None

    @staticmethod
    def _decrement(counter, key):
        counter[key] -= 1
        if not counter[key]:
            del counter[key]

    def features(self, event, *, emit=True):
        if self.last and (event.time <= self.last.time or event.subject != self.subject):
            raise ValueError("Historique hors ordre ou utilisateur différent.")
        for name, duration in WINDOWS:
            queue = self.windows[name]
            while queue and queue[0].time < event.time - duration:
                expired = queue.popleft()
                self.failures[name] -= not expired.success
                if expired.ip and name == "24h":
                    self._decrement(self.ips_24h, expired.ip)
                if name == "30j":
                    self.hour_sum -= (expired.time // 3_600_000) % 24
                    if expired.success and expired.ip:
                        self._decrement(self.ips_success, expired.ip)
        if not emit:
            return None
        history = self.windows["30j"]
        last = history[-1] if history else None
        hour = (event.time // 3_600_000) % 24
        try_count = [len(self.windows[name]) + 1 for name, _ in WINDOWS[:3]]
        failures = [self.failures[name] + int(not event.success) for name, _ in WINDOWS[:3]]
        successes = len(history) - self.failures["30j"]
        return dict(zip(NATIVE, (
            *try_count, try_count[0] / try_count[2], *failures,
            failures[0] / try_count[0],
            0 if event.success else 1 + (min(self.streak, len(history)) if last else 0),
            self.failures["30j"] / len(history) if history else 0,
            hour, (event.time // DAY + 3) % 7,
            math.sin(math.tau * hour / 24), math.cos(math.tau * hour / 24),
            (event.time - last.time) / 1000 if last else 0,
            abs(hour - self.hour_sum / len(history)) if history else 0,
            int(bool(event.ip and successes and not self.ips_success[event.ip])),
            self.ips_success[event.ip] / successes if event.ip and successes else 0,
            int(bool(last and event.ip and last.ip and event.ip != last.ip)),
            len(self.ips_24h) + int(bool(event.ip and event.ip not in self.ips_24h)),
            len(history), (event.time - history[0].time) / DAY if history else 0,
            int(not event.subject), int(not event.ip),
        ), strict=True))

    def append(self, event):
        if not event.subject:
            return
        if self.last and (event.subject != self.subject or event.time < self.last.time):
            raise ValueError("Historique hors ordre ou utilisateur différent.")
        self.subject = event.subject
        self.last = event
        self.streak = 0 if event.success else self.streak + 1
        for name, _ in WINDOWS:
            self.windows[name].append(event)
            self.failures[name] += not event.success
        if event.ip:
            self.ips_24h[event.ip] += 1
            if event.success:
                self.ips_success[event.ip] += 1
        self.hour_sum += (event.time // 3_600_000) % 24
