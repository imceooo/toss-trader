"""
전략의 베이스 클래스
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
@dataclass
class Signal:
    symbol: str
    action: str  # BUY, SELL, HOLD
    quantity: int = 0
    price: int = 0
    reason: str = ""
    timestamp: Optional[str] = None
class BaseStrategy(ABC):
    def __init__(self, name: str = "BaseStrategy"):
        self.name = name
        self._signals: list[Signal] = []
    @abstractmethod
    def on_tick(self, tick_data: dict) -> Optional[Signal]: pass
    @abstractmethod
    def on_bar(self, bar_data: dict) -> Optional[Signal]: pass
    def generate_signal(self, symbol: str, action: str, quantity: int = 0, price: int = 0, reason: str = "") -> Signal:
        from datetime import datetime
        signal = Signal(symbol=symbol, action=action, quantity=quantity, price=price, reason=reason, timestamp=datetime.now().isoformat())
        self._signals.append(signal)
        return signal
    def get_signals(self) -> list[Signal]: return self._signals.copy()
    def clear_signals(self): self._signals.clear()