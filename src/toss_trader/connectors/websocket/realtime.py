"""
실시간 웹소켓 연결 모듈
"""
import json, time, logging
from typing import Optional, Callable, Dict
logger = logging.getLogger(__name__)
class RealtimeConnection:
    WS_URL = "wss://openapi-ws.tossinvest.com/ws/v1"
    def __init__(self, token: str):
        self.token = token
        self._ws = None
        self._connected = False
        self.on_trade: Optional[Callable] = None
        self.on_orderbook: Optional[Callable] = None
        self.on_price: Optional[Callable] = None
        self.on_order_event: Optional[Callable] = None
        self._subscriptions: Dict[str, list] = {}
        self._keepalive_interval = 30
        self._last_pong_time = 0
    def connect(self) -> bool:
        try:
            import websockets
            self._ws = websockets.connect(self.WS_URL, additional_headers={"Authorization": f"Bearer {self.token}"}, ping_interval=None)
            self._connected = True
            self._last_pong_time = time.time()
            logger.info("WebSocket 연결 성공")
            return True
        except ImportError:
            logger.error("websockets 패키지가 필요합니다. pip install websockets")
            return False
        except Exception as e:
            logger.error(f"WebSocket 연결 실패: {e}")
            return False
    def disconnect(self):
        if self._ws:
            try:
                import asyncio
                asyncio.get_event_loop().run_until_complete(self._ws.close())
            except Exception: pass
            self._connected = False
            logger.info("WebSocket 연결 해제")
    def subscribe_trades(self, symbols: list) -> bool:
        return self._subscribe("trade", symbols)
    def subscribe_orderbooks(self, symbols: list, depth: int = 10) -> bool:
        return self._subscribe("orderbook", symbols, {"depth": depth})
    def subscribe_prices(self, symbols: list) -> bool:
        return self._subscribe("price", symbols)
    def _subscribe(self, channel: str, symbols: list, params: Optional[Dict] = None) -> bool:
        if not self._connected or not self._ws:
            logger.error("WebSocket에 연결되지 않았습니다.")
            return False
        request = {"jsonrpc": "2.0", "method": "trade.subscribe", "params": {"channel": channel, "symbols": symbols}}
        if params: request["params"]["options"] = params
        import asyncio
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self._ws.send(json.dumps(request)))
            loop.close()
            self._subscriptions[channel] = symbols
            logger.info(f"구독 요청 전송: {channel} - {symbols}")
            return True
        except Exception as e:
            logger.error(f"구독 실패: {e}")
            return False
    def send_keepalive(self) -> bool:
        if not self._connected or not self._ws: return False
        import asyncio
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self._ws.send(json.dumps({"jsonrpc": "2.0", "method": "trade.keepalive"})))
            loop.close()
            self._last_pong_time = time.time()
            return True
        except Exception as e:
            logger.error(f"keepalive 실패: {e}")
            return False
    def process_message(self, message: str):
        try:
            data = json.loads(message)
            msg_type = data.get("type", "") or data.get("channel", "")
            if "trade" in msg_type and self.on_trade: self.on_trade(data)
            elif "orderbook" in msg_type and self.on_orderbook: self.on_orderbook(data)
            elif "price" in msg_type and self.on_price: self.on_price(data)
            elif "order" in msg_type and self.on_order_event: self.on_order_event(data)
        except json.JSONDecodeError as e:
            logger.error(f"메시지 파싱 실패: {e}")
        except Exception as e:
            logger.error(f"메시지 처리 중 오류: {e}")
    def run(self, message_callback: Optional[Callable] = None):
        if not self._connected or not self._ws:
            logger.error("WebSocket에 연결되지 않았습니다.")
            return
        import asyncio
        async def _run():
            try:
                while True:
                    if time.time() - self._last_pong_time > self._keepalive_interval * 2: self.send_keepalive()
                    message = await self._ws.recv()
                    if message_callback: message_callback(message)
                    else: self.process_message(message)
            except Exception as e:
                logger.error(f"WebSocket 루프 오류: {e}")
        try: asyncio.run(_run())
        except KeyboardInterrupt: logger.info("사용자에 의해 중단됨")
        finally: self.disconnect()