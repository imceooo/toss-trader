"""
토스증권 Open API 기반 주식 트레이딩 프레임워크
"""
import logging
from typing import Optional, Dict, Any, List
from .connectors.rest.client import TossApiClient
from .models import OrderResult, HoldingInfo, MarketPriceInfo, AccountInfo, OrderInfo, CommissionInfo

logger = logging.getLogger(__name__)

class TossTrader:
    def __init__(self, client_id: str = "", client_secret: str = "", account_seq: str = "1", base_url: str = "https://openapi.tossinvest.com", demo_mode: bool = False):
        self.client_id = client_id
        self.account_seq = account_seq
        self._api_client = TossApiClient(base_url=base_url, client_id=client_id, client_secret=client_secret, account_seq=account_seq, demo_mode=demo_mode)
        logger.info("TossTrader 초기화 완료")

    def get_market_price(self, symbol: str) -> MarketPriceInfo:
        result = self._api_client.get_market_price(symbol)
        if not result:
            raise Exception(f"시세 조회 실패: {symbol}")
        info = MarketPriceInfo(
            symbol=symbol,
            current_price=result.get('current_price', 0),
            opening_price=result.get('opening_price', 0),
            high_price=result.get('high_price', 0),
            low_price=result.get('low_price', 0),
            previous_close=result.get('previous_close', 0),
            change=result.get('change', ''),
            volume=result.get('volume', 0)
        )
        if info.previous_close > 0 and info.current_price > 0:
            info.price_change = info.current_price - info.previous_close
        return info

    def get_market_candles(self, symbol: str, interval: str = "minute1", count: int = 50) -> List[Dict]:
        return self._api_client.get_market_candles(symbol, interval, count)

    def buy(self, symbol: str, quantity: int, price: int, order_type: str = "LIMIT", client_order_id: Optional[str] = None) -> OrderResult:
        if order_type == "MARKET":
            result = self._api_client.buy_market(symbol, quantity)
        else:
            result = self._api_client.buy_stock(symbol, quantity, price, client_order_id=client_order_id)
        return OrderResult(
            order_id=result.get('order_id', ''), symbol=symbol, side="BUY", order_type=order_type,
            quantity=quantity, price=price, status=result.get('status', ''),
            message=result.get('error', '주문 성공') if not result.get('success') else ''
        )

    def sell(self, symbol: str, quantity: int, price: int, order_type: str = "LIMIT", client_order_id: Optional[str] = None) -> OrderResult:
        if order_type == "MARKET":
            result = self._api_client.sell_market(symbol, quantity)
        else:
            result = self._api_client.sell_stock(symbol, quantity, price, client_order_id=client_order_id)
        return OrderResult(
            order_id=result.get('order_id', ''), symbol=symbol, side="SELL", order_type=order_type,
            quantity=quantity, price=price, status=result.get('status', ''),
            message=result.get('error', '주문 성공') if not result.get('success') else ''
        )

    def buy_market(self, symbol: str, quantity: int) -> OrderResult:
        return self.buy(symbol, quantity, 0, order_type="MARKET")

    def sell_market(self, symbol: str, quantity: int) -> OrderResult:
        return self.sell(symbol, quantity, 0, order_type="MARKET")

    def buy_usd(self, symbol: str, amount_usd: float) -> OrderResult:
        result = self._api_client.place_order(symbol=symbol, side="BUY", order_type="MARKET", order_amount=amount_usd)
        return OrderResult(
            order_id=result.get('order_id', ''), symbol=symbol, side="BUY", order_type="MARKET",
            quantity=0, price=int(amount_usd), status=result.get('status', ''),
            message=result.get('error', '주문 성공') if not result.get('success') else ''
        )

    def sell_fractional(self, symbol: str, quantity: float) -> OrderResult:
        result = self._api_client.place_order(symbol=symbol, side="SELL", order_type="MARKET", quantity=quantity)
        return OrderResult(
            order_id=result.get('order_id', ''), symbol=symbol, side="SELL", order_type="MARKET",
            quantity=int(quantity), price=0, status=result.get('status', ''),
            message=result.get('error', '주문 성공') if not result.get('success') else ''
        )

    def cancel_order(self, order_id: str) -> bool:
        result = self._api_client.cancel_order(order_id)
        return result.get('success', False)

    def get_holdings(self) -> List[HoldingInfo]:
        holdings = self._api_client.get_holdings()
        return [HoldingInfo(
            symbol=h.get('symbol', ''), stock_name=h.get('stock_name', ''),
            quantity=h.get('quantity', 0), average_price=h.get('average_price', 0),
            current_price=h.get('current_price', 0), market_value=h.get('market_value', 0),
            profit_loss=h.get('profit_loss', 0), profit_loss_rate=h.get('profit_loss_rate', 0.0)
        ) for h in holdings]

    def get_buying_power(self) -> int:
        return self._api_client.get_buying_power("KRW")

    def get_commissions(self) -> CommissionInfo:
        result = self._api_client.get_commissions("KR")
        return CommissionInfo(
            buy_rate=result.get('buy_rate', 0), sell_rate=result.get('sell_rate', 0),
            min_commission=result.get('min_commission', 0), max_commission=result.get('max_commission', 0)
        )

    def get_account_info(self) -> AccountInfo:
        buying_power = self.get_buying_power()
        holdings = self.get_holdings()
        total_market_value = sum(h.market_value for h in holdings)
        total_cost = sum(h.average_price * h.quantity for h in holdings)
        total_profit_loss = total_market_value - total_cost
        profit_loss_rate = (total_profit_loss / total_cost) * 100 if total_cost > 0 else 0
        return AccountInfo(
            account_seq=self.account_seq, buying_power=buying_power,
            total_market_value=total_market_value, total_cost=total_cost,
            total_profit_loss=total_profit_loss, total_profit_loss_rate=profit_loss_rate
        )

    def get_conditional_orders(self) -> List[Dict]:
        return self._api_client.get_conditional_orders()

    def create_conditional_order(self, symbol: str, side: str, trigger_price: int, order_type: str = "LIMIT", price: int = 0, quantity: int = 0) -> Dict:
        return self._api_client.create_conditional_order(symbol, side, trigger_price, order_type, price, quantity)

    def get_websocket_connection(self):
        from .connectors.websocket.realtime import RealtimeConnection
        token = self._api_client.get_token()
        return RealtimeConnection(token)

    def format_price(self, price: int) -> str:
        return f"{price:,}원"

    def close(self):
        self._api_client.close()