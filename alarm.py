"""Se confirma una caída solo si persiste, para reducir falsas alarmas."""


class FallAlarm:
    def __init__(self, confirm: float = 1.5, clear: float = 3.0, gap: float = 0.4):
        self.confirm, self.clear, self.gap = confirm, clear, gap
        self.first = self.last = None
        self.active = False

    def update(self, detected: bool, now: float) -> str | None:
        """Se devuelve 'ALERT' o 'CLEAR' al cambiar de estado; None en otro caso."""
        if detected:
            if self.last is None or now - self.last > self.gap:
                self.first = now
            self.last = now
            if not self.active and now - self.first >= self.confirm:
                self.active = True
                return "ALERT"
        elif self.active and now - self.last >= self.clear:
            self.active = False
            return "CLEAR"
        return None
