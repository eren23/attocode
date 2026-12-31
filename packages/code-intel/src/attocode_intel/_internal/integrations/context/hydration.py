"""Progressive hydration state and tier classification.

Determines how aggressively to index a repository based on its size,
and tracks progressive indexing state across phases.
"""
from __future__ import annotations

import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass, field

# Tier constants
TIER_SMALL = "small"
TIER_MEDIUM = "medium"
TIER_LARGE = "large"
TIER_HUGE = "huge"

# Tier boundaries (source file count)
_MEDIUM_THRESHOLD = 1_000
_LARGE_THRESHOLD = 5_000
_HUGE_THRESHOLD = 20_000

# Skeleton parse budgets per tier
_SKELETON_BUDGETS = {
    TIER_SMALL: None,    # None = parse all
    TIER_MEDIUM: 500,
    TIER_LARGE: 300,
    TIER_HUGE: 200,
}


# ponytail: one fixed limit in seconds, for a call that waits for a background job in an unknown way.
PAUSE_LIMIT = 10.0


class BackgroundPause:
    """Let a running tool call go before the background index jobs.

    A job shares one Python process with the call and makes it many times slower.
    One worker runs the calls of a workspace, so only one call is active at a time.
    """

    def __init__(self) -> None:
        self._free = threading.Event()
        self._free.set()
        self._caller = 0
        self._until = 0.0

    @contextmanager
    def call(self):
        """Pause the background jobs while a tool call runs."""
        self._caller = threading.get_ident()
        self._until = time.monotonic() + PAUSE_LIMIT
        self._free.clear()
        try:
            yield
        finally:
            self._free.set()

    def resume(self) -> None:
        """End the pause, because the call needs a job or a lock that a job can hold."""
        if threading.get_ident() == self._caller:
            self._free.set()

    def wait(self) -> None:
        """Wait in a background job until no call runs. The call itself never waits."""
        if not self._free.is_set() and threading.get_ident() != self._caller:
            self._free.wait(max(0.0, self._until - time.monotonic()))


def classify_tier(source_file_count: int) -> str:
    """Classify repo into a hydration tier based on source file count."""
    if source_file_count >= _HUGE_THRESHOLD:
        return TIER_HUGE
    if source_file_count >= _LARGE_THRESHOLD:
        return TIER_LARGE
    if source_file_count >= _MEDIUM_THRESHOLD:
        return TIER_MEDIUM
    return TIER_SMALL


def skeleton_budget(tier: str, total_files: int) -> int:
    """Return how many files to parse in Phase 1 (skeleton)."""
    budget = _SKELETON_BUDGETS.get(tier)
    if budget is None:
        return total_files  # small: parse all
    return min(budget, total_files)


@dataclass
class HydrationState:
    """Tracks progressive indexing state."""
    tier: str = TIER_SMALL
    total_files: int = 0
    parsed_files: int = 0
    reference_indexed_files: int = 0
    dep_graph_files: int = 0
    embedding_coverage: float = 0.0
    phase: str = "skeleton"              # skeleton | hydrating | ready
    started_at: float = field(default_factory=time.monotonic)

    @property
    def parse_coverage(self) -> float:
        if self.total_files == 0:
            return 1.0
        return self.parsed_files / self.total_files

    @property
    def reference_coverage(self) -> float:
        if self.total_files == 0:
            return 1.0
        return self.reference_indexed_files / self.total_files

    @property
    def elapsed_ms(self) -> float:
        return (time.monotonic() - self.started_at) * 1000

    def to_dict(self) -> dict:
        return {
            "tier": self.tier,
            "phase": self.phase,
            "total_files": self.total_files,
            "parsed_files": self.parsed_files,
            "parse_coverage": round(self.parse_coverage, 3),
            "reference_indexed_files": self.reference_indexed_files,
            "reference_coverage": round(self.reference_coverage, 3),
            "dep_graph_files": self.dep_graph_files,
            "embedding_coverage": round(self.embedding_coverage, 3),
            "elapsed_ms": round(self.elapsed_ms, 1),
        }
