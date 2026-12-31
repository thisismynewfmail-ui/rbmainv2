edits = [
('''        if self.tw is not None and self.phase == "active" and self.in_play(player):
            # the twist has a say in who may say what
            if self.tw.mute and self.twist["on"]:
''',
'''        if self.tw is not None and self.phase == "active":
            # the twist has a say in what the living hear
            if self.tw.mute and self.twist["on"]:
'''),
('''        if self.twist["on"]:
            self._twist_hook("caught", shooter, murderer)
''',
'''        if self.twist["on"]:
            if self.tw is not None and self.tw.badge:
                self.badge(shooter, self.tw.badge)
            self._twist_hook("caught", shooter, murderer)
'''),
]
