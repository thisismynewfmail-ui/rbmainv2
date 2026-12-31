edits = [
('''    def chat(self, player: Player, text: str) -> Optional[str]:
        """Somebody still in the case says something (a bot's line too): what
        is heard, or None for nothing at all (say why with ``note``)."""
        return text
''',
'''    def chat(self, player: Player, text: str) -> Optional[str]:
        """Somebody the living can hear says something (a bot's line too, or
        a latecomer's, watching): what is heard, or None for nothing at all
        (say why with ``note``).  The dead talk among themselves, unasked."""
        return text
'''),
('''    def snapshot(self) -> Any:
        """What moves, every tick (``data(tw)`` in the script): keep it
        small, or None for nothing."""
        return None
''',
'''    def snapshot(self) -> Any:
        """What moves, every tick and through the countdown too (``data(tw)``
        in the script): keep it small, or None for nothing."""
        return None
'''),
('''    def selftest(self, result: Dict[str, Any]) -> List[Tuple[str, bool, Any]]:
        c = self.w.counts
        return [(name, bool(ok(c)), detail(c)) for name, ok, detail in self.tests]
''',
'''    def selftest(self, result: Dict[str, Any]) -> List[Tuple[str, bool, Any]]:
        """Rows for tools/eventtests.py: (name, passed, detail).  Go by the
        world's ``counts`` (this may be a twist fresh made, never set up)."""
        c = self.w.counts
        return [(name, bool(ok(c)), detail(c)) for name, ok, detail in self.tests]
'''),
]
