"""Étude de recette autonome. Ce code n'est pas importé par la détection."""
from collections import Counter
from datetime import datetime, timedelta, timezone
from unittest import TestCase

WINDOW = timedelta(minutes=10)
HISTORY = timedelta(days=30)
MINIMUM = 20


def decisions(now, attempts):
    """Les événements fournis sont les tentatives d’un seul compte."""
    start = now - WINDOW
    current = sum(start <= timestamp <= now for timestamp in attempts)
    bins = Counter()
    for timestamp in attempts:
        if not now - HISTORY <= timestamp < start:
            continue
        aligned = timestamp.replace(minute=timestamp.minute // 10 * 10, second=0, microsecond=0)
        if aligned >= now - HISTORY and aligned + WINDOW <= start:
            bins[aligned] += 1
    fixed = current >= 10
    # Comparaison entière, équivalente à current > 3 * moyenne.
    relative = current * len(bins) > 3 * sum(bins.values()) if len(bins) >= MINIMUM else fixed
    return current, len(bins), fixed, relative


class RelativeVolumeStudy(TestCase):
    now = datetime(2026, 1, 31, 12, 4, tzinfo=timezone.utc)

    def history(self, bins, attempts_per_bin):
        return [self.now - timedelta(hours=1, minutes=10 * index)
                for index in range(bins) for _ in range(attempts_per_bin)]

    def test_low_baseline_and_strict_boundary(self):
        low = self.history(20, 1)
        self.assertEqual(decisions(self.now, low + [self.now] * 3), (3, 20, False, False))
        self.assertEqual(decisions(self.now, low + [self.now] * 4), (4, 20, False, True))

    def test_high_baseline_and_fixed_fallback(self):
        self.assertEqual(decisions(self.now, self.history(20, 5) + [self.now] * 10), (10, 20, True, False))
        self.assertEqual(decisions(self.now, self.history(19, 1) + [self.now] * 10), (10, 19, True, True))
        self.assertEqual(decisions(self.now, [self.now] * 9), (9, 0, False, False))

    def test_excludes_partial_bins_and_future_includes_current_boundary(self):
        events = [
            self.now - timedelta(days=30),
            self.now - timedelta(minutes=11),
            self.now - WINDOW,
            self.now + timedelta(seconds=1),
        ]
        self.assertEqual(decisions(self.now, events), (1, 0, False, False))
