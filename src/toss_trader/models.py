"""
데이터 모델 정의
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class OrderResult:
    """주문 결과"""
    order_id: str = ""
    symbol: str = ""
    side: str = ""  # BUY or SELL
    order_type: str = ""  # LIMIT or MARKET
    quantity: int = 0
    price: int = 0
    status: str = ""
    currency: str = ""
    ordered_at: Optional[str] = None
    executed_quantity: int = 0
    executed_price: int = 0
    message: str = ""

    def __str__(self):
        return (f"주문 ID: {self.order_id}\n"
                f"종목: {self.symbol} | 방향: {self.side} | 유형: {self.order_type}\n"
                f"수량: {self.quantity} | 가격: {self.price:,}원\n"
                f"상태: {self.status}")


@dataclass
class HoldingInfo:
    """보유 종목 정보"""
    symbol: str = ""
    stock_name: str = ""
    quantity: int = 0
    average_price: int = 0
    current_price: int = 0
    market_value: int = 0
    profit_loss: int = 0
    profit_loss_rate: float = 0.0
    currency: str = "KRW"

    def __str__(self):
        pl_sign = "+" if self.profit_loss >= 0 else ""
        return (f"{self.stock_name} ({self.symbol})\n"
                f"  보유수량: {self.quantity}주 | 평균매수가: {self.average_price:,}원\n"
                f"  현재가: {self.current_price:,}원 | 평가금액: {self.market_value:,}원\n"
                f"  손익: {pl_sign}{self.profit_loss:,}원 ({pl_sign}{self.profit_loss_rate:.2f}%)")


@dataclass
class MarketPriceInfo:
    """시세 정보"""
    symbol: str = ""
    stock_name: str = ""
    current_price: int = 0
    opening_price: int = 0
    high_price: int = 0
    low_price: int = 0
    previous_close: int = 0
    change: str = ""  # UP, DOWN, FLAT
    price_change: int = 0
    volume: int = 0
    market_cap: int = 0
    upper_limit: int = 0
    lower_limit: int = 0
    currency: str = "KRW"

    def __str__(self):
        change_sign = "+" if self.change == "UP" else ""
        return (f"{self.stock_name} ({self.symbol})\n"
                f"  현재가: {self.current_price:,}원\n"
                f"  전일 대비: {change_sign}{self.price_change:,}원 ({change_sign}{self.price_change/100:.2f}%)\n"
                f"  등락: {self.change}\n"
                f"  시가: {self.opening_price:,}원 | 고가: {self.high_price:,}원 | 저가: {self.low_price:,}원\n"
                f"  거래량: {self.volume:,}주")


@dataclass
class AccountInfo:
    """계좌 정보"""
    account_seq: str = ""
    account_type: str = ""
    buying_power: int = 0
    total_market_value: int = 0
    total_cost: int = 0
    total_profit_loss: int = 0
    total_profit_loss_rate: float = 0.0
    currency: str = "KRW"

    def __str__(self):
        pl_sign = "+" if self.total_profit_loss >= 0 else ""
        return (f"계좌: {self.account_seq}\n"
                f"  매수가능금액: {self.buying_power:,}원\n"
                f"  총 평가금액: {self.total_market_value:,}원\n"
                f"  총 손익: {pl_sign}{self.total_profit_loss:,}원 ({pl_sign}{self.total_profit_loss_rate:.2f}%)")


@dataclass
class OrderInfo:
    """주문 정보 (조회용)"""
    order_id: str = ""
    symbol: str = ""
    stock_name: str = ""
    side: str = ""
    order_type: str = ""
    quantity: int = 0
    price: int = 0
    status: str = ""
    ordered_at: Optional[str] = None

    def __str__(self):
        return (f"[{self.order_id}] {self.stock_name}({self.symbol})\n"
                f"  {self.side} | {self.order_type} | 수량:{self.quantity} | 가격:{self.price:,}원\n"
                f"  상태: {self.status} | 주문시간: {self.ordered_at}")


@dataclass
class CommissionInfo:
    """수수료 정보"""
    buy_rate: float = 0.0
    sell_rate: float = 0.0
    min_commission: int = 0
    max_commission: int = 0
    currency: str = "KRW"

    def __str__(self):
        return (f"매수 수수료: {self.buy_rate:.4f}%\n"
                f"매도 수수료: {self.sell_rate:.4f}%\n"
                f"최소 수수료: {self.min_commission:,}원\n"
                f"최대 수수료: {self.max_commission:,}원")