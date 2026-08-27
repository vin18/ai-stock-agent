class AgentState:
    def __init__(self):
        self.active_stock = None
        self.comparison_stocks = []
        self.last_topic = None

    def update_stock(self, symbol: str):
        if symbol:
            self.active_stock = symbol.upper()
            self.last_topic = "stock"

    def add_comparison_stock(self, symbol: str):
        if not symbol:
            return

        symbol = symbol.upper()

        if symbol not in self.comparison_stocks:
            self.comparison_stocks.append(symbol)

    def load_from_memory(self, memories: dict):
        favorite_stocks = memories.get("favorite_stocks", "")
        if favorite_stocks:
            for symbol in favorite_stocks.split(","):
                self.add_comparison_stock(symbol.strip())

    def to_dict(self):
        return {
            "active_stock": self.active_stock,
            "comparison_stocks": self.comparison_stocks,
            "last_topic": self.last_topic,
        }