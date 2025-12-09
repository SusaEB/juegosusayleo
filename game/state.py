# game/state.py
class GameState:
    def __init__(self):
        # estadísticas simples (puedes expandir)
        self.stats = {
            "bondad": 0,
            "curiosidad": 0,
            "energia": 10
        }
        # flags para controlar el flujo
        self.flags = {
            "ayudo_zorro": False,
            "intento_puente": False,
            "resolvio_canasta": False,
            "pista_valida": False
        }

    # stats
    def change_stat(self, key, amount):
        if key in self.stats:
            self.stats[key] += amount

    def get_stat(self, key):
        return self.stats.get(key, 0)

    # flags
    def set_flag(self, key, value=True):
        self.flags[key] = value

    def get_flag(self, key):
        return self.flags.get(key, False)

    # helper para debug
    def __repr__(self):
        return f"<GameState stats={self.stats} flags={self.flags}>"
