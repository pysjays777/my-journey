"""Debounce bursts of messages, analyse once per burst, open one ticket per issue.

Customers send "hi", then an order number, then the real question. Analysing each message
wastes calls and decides on fragments, so each conversation waits QUIET seconds after its
last message (but never more than MAX_WAIT after its first) before one analysis runs.
"""
from collections import defaultdict

from .analyzer import KeywordAnalyzer, is_small_talk

QUIET = 30
MAX_WAIT = 120


class Triage:
    def __init__(self, analyzer=None):
        self.analyzer = analyzer or KeywordAnalyzer()
        self.pending = defaultdict(list)        # conv -> [(t, text)]
        self.open = defaultdict(set)            # conv -> {category}
        self.tickets = []
        self.calls = []                         # times the analyzer ran
        self.skipped_small_talk = 0

    def receive(self, t, conv, text):
        self.flush(t)
        self.pending[conv].append((t, text))

    def due(self, conv, now):
        msgs = self.pending[conv]
        return msgs and (now - msgs[-1][0] >= QUIET or now - msgs[0][0] >= MAX_WAIT)

    def flush(self, now):
        for conv in list(self.pending):
            if self.due(conv, now):
                self._analyze(conv, now)

    def _analyze(self, conv, now):
        texts = [m for _, m in self.pending.pop(conv)]
        if is_small_talk(texts) and not self.open[conv]:
            self.skipped_small_talk += 1
            return
        self.calls.append(now)
        for issue in self.analyzer.analyze(texts):
            if issue.category in self.open[conv]:
                continue                         # same problem again: no second ticket
            self.open[conv].add(issue.category)
            self.tickets.append({"t": now, "conv": conv, "category": issue.category,
                                 "urgency": issue.urgency, "evidence": issue.evidence})
