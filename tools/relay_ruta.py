"""Abonnements locaux au flux Ruta. Ce module reste dans les outils de développement."""


class RutaTelemetry:
    max_line = 900

    def __init__(self, clients, entered, send):
        self.clients = clients
        self.entered = entered
        self.send = send
        self.targets = {}

    def disconnect(self, client):
        game = self.targets.pop(client, None)
        if game is not None and game not in self.targets.values():
            self.send(game, "RUTASTOP\n")
        for pilot, game in list(self.targets.items()):
            if game is client:
                del self.targets[pilot]

    def handle(self, client, parts):
        if parts[0] == "RUTASUB" and client.pilot:
            if len(parts) != 2 or not parts[1].isdigit() or len(parts[1]) > 3:
                return True
            pid = int(parts[1])
            game = next((game for game in self.clients.values()
                         if game.pid == pid and not game.pilot and self.entered(game)), None)
            if game is not None and self.targets.get(client) is not game:
                self.disconnect(client)
                first = game not in self.targets.values()
                self.targets[client] = game
                if first:
                    self.send(game, "RUTASTART\n")
            return True
        if parts[0] == "RUTA":
            if not client.pilot and self.entered(client):
                payload = " ".join(parts[1:])
                for pilot, game in list(self.targets.items()):
                    if game is client:
                        self.send(pilot, f"RUTA {client.pid} {payload}\n")
            return True
        return False
