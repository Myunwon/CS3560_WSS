from dataclasses import dataclass


@dataclass
class Offer:
    """The player gives `give` and receives `get` (dicts of gold/water/food)."""
    give: dict
    get: dict

    def gain(self):
        got = sum(self.get.values())
        return (sum(self.give.values()) - got) / got

    def scaled_to(self, ratio):
        """Same give, with get cut so the trader's gain meets `ratio` - 1."""
        factor = sum(self.give.values()) / (ratio * sum(self.get.values()))
        get = {k: int(v * factor) for k, v in self.get.items()}
        return Offer(self.give, get) if sum(get.values()) else None


class Trader:
    start_gain, max_rounds = 0.10, 5

    def __init__(self):
        self.quit_turn = -1
        self.reset()

    def reset(self):
        self.rounds, self.required = 0, self.start_gain

    def respond(self, offer, turn):
        """Returns ("accept"|"counter"|"reject", offer)."""
        if offer.gain() >= self.required:
            self.reset()
            return "accept", offer
        self.rounds += 1
        counter = offer.scaled_to(1 + self.required)
        if self.rounds >= self.max_rounds or counter is None:
            self.reset()
            return "reject", None
        self.after_counter()
        return "counter", counter

    def after_counter(self):
        pass


class FairTrader(Trader):
    pass


class GreedyTrader(Trader):
    start_gain, max_rounds = 0.50, 6

    def after_counter(self):
        self.required = max(0.20, self.required - 0.10)


class ImpatientTrader(Trader):
    start_gain = 0.15

    def reset(self):
        super().reset()
        self.patience = 3

    def respond(self, offer, turn):
        verdict, deal = super().respond(offer, turn)
        if verdict == "counter":
            self.patience -= 1
            if self.patience == 0:
                self.quit_turn = turn
                self.reset()
                return "reject", None
        return verdict, deal
