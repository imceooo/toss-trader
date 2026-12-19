"""
데이터 모델 정의
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class OrderResult:
    order_id: str = ""
    symbol: str = ""
    side: str = ""
    order_type: str = ""
    quantity: int = 0
    price: int = 0
    status: str = ""
    currency: str = ""
    ordered_at: Optional[str] = None
    executed_quantity: int = 0
    executed_price: int = 0
    message: str = ""

@dataclass
class HoldingInfo:
    symbol: str = ""
    stock_name: str = ""
    quantity: int = 0
    average_price: int = 0
    current_price: int = 0
    market_value: int = 0
    profit_loss: int = 0
    profit_loss_rate: float = 0.0
    currency: str = "KRW"

@dataclass
class MarketPriceInfo:
    symbol: str = ""
    stock_name: str = ""
    current_price: int = 0
    opening_price: int = 0
    high_price: int = 0
    low_price: int = 0
    previous_close: int = 0
    change: str = ""
    price_change: int = 0
    volume: int = 0
    market_cap: int = 0
    upper_limit: int = 0
    lower_limit: int = 0
    currency: str = "KRW"

@dataclass
class AccountInfo:
    account_seq: str = ""
    account_type: str = ""
    buying_power: int = 0
    total_market_value: int = 0
    total_cost: int = 0
    total_profit_loss: int = 0
    total_profit_loss_rate: float = 0.0
    currency: str = "KRW"

@dataclass
class OrderInfo:
    order_id: str = ""
    symbol: str = ""
    stock_name: str = ""
    side: str = ""
    order_type: str = ""
    quantity: int = 0
    price: int = 0
    status: str = ""
    ordered_at: Optional[str] = None

@dataclass
class CommissionInfo:
    buy_rate: float = 0.0
    sell_rate: float = 0.0
    min_commission: int = 0
    max_commission: int = 0
    currency: str = "KRW"