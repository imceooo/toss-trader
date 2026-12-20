"""
이동평균 크로스오버 전략
"""
from typing import Optional
from collections import deque
from .base import BaseStrategy, Signal
class MovingAverageCrossoverStrategy(BaseStrategy):
    def __init__(self, short_period: int = 5, long_period: int = 20, buy_quantity: int = 10, sell_all_on_sell: bool = True):
        super().__init__(name="MovingAverageCrossover")
        self.short_period = short_period
        self.long_period = long_period
        self.buy_quantity = buy_quantity
        self.sell_all_on_sell = sell_all_on_sell
        self._prices: dict[str, deque] = {}
    def on_bar(self, bar_data: dict) -> Optional[Signal]:
        symbol = bar_data.get('symbol', '')
        close_price = bar_data.get('close', 0)
        if symbol not in self._prices:
            self._prices[symbol] = deque(maxlen=self.long_period * 2)
        self._prices[symbol].append(close_price)
        prices = list(self._prices[symbol])
        if len(prices) < self.long_period + 1: return None
        short_ma = sum(prices[-self.short_period:]) / self.short_period
        long_ma = sum(prices[-self.long_period:]) / self.long_period
        if len(prices) < self.long_period + 2: return None
        prev_short_ma = (sum(prices[-self.short_period-1:-1]) / self.short_period)
        prev_long_ma = (sum(prices[-self.long_period-1:-1]) / self.long_period)
        if prev_short_ma <= prev_long_ma and short_ma > long_ma:
            return self.generate_signal(symbol=symbol, action="BUY", quantity=self.buy_quantity, price=int(close_price), reason=f"골든크로스 발생 (단기MA:{short_ma:.0f} > 장기MA:{long_ma:.0f})")
        elif prev_short_ma >= prev_long_ma and short_ma < long_ma:
            return self.generate_signal(symbol=symbol, action="SELL", quantity=self.buy_quantity if not self.sell_all_on_sell else 0, price=int(close_price), reason=f"데드크로스 발생 (단기MA:{short_ma:.0f} < 장기MA:{long_ma:.0f})")
        return None
    def on_tick(self, tick_data: dict) -> Optional[Signal]: return self.on_bar(tick_data)