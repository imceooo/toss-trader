"""
토스증권 Open API REST 클라이언트

데모 모드: API 키 없이 샘플 데이터로 테스트 가능
"""
import time, json, logging, random
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import requests
logger = logging.getLogger(__name__)
class TossApiClient:
    SAMPLE_STOCKS = {
        "005930": {"name": "삼성전자", "price": 72500, "sector": "IT/컴퓨터", "market": "KR"},
        "000660": {"name": "SK하이닉스", "price": 185000, "sector": "IT/컴퓨터", "market": "KR"},
        "373220": {"name": "LG에너지솔루션", "price": 420000, "sector": "2차전지", "market": "KR"},
        "035420": {"name": "카카오뱅크", "price": 28500, "sector": "은행", "market": "KR"},
        "005935": {"name": "삼성전자우", "price": 61000, "sector": "IT/컴퓨터", "market": "KR"},
        "207940": {"name": "키움증권", "price": 285000, "sector": "증권", "market": "KR"},
        "068270": {"name": "셀트리온", "price": 135000, "sector": "생명공학", "market": "KR"},
        "006400": {"name": "LG화학", "price": 425000, "sector": "석유화학", "market": "KR"},
        "AAPL": {"name": "Apple Inc.", "price": 195.00, "sector": "Technology", "market": "US"},
        "GOOGL": {"name": "Alphabet Inc.", "price": 141.00, "sector": "Technology", "market": "US"},
        "MSFT": {"name": "Microsoft Corp.", "price": 378.00, "sector": "Technology", "market": "US"},
        "TSLA": {"name": "Tesla Inc.", "price": 248.00, "sector": "Auto", "market": "US"},
        "AMZN": {"name": "Amazon.com Inc.", "price": 178.00, "sector": "E-commerce", "market": "US"},
        "NVDA": {"name": "NVIDIA Corp.", "price": 480.00, "sector": "Semiconductor", "market": "US"},
        "META": {"name": "Meta Platforms Inc.", "price": 355.00, "sector": "Technology", "market": "US"},
        "NFLX": {"name": "Netflix Inc.", "price": 485.00, "sector": "Entertainment", "market": "US"}
    }
    def __init__(self, base_url: str = "https://openapi.tossinvest.com", client_id: str = "", client_secret: str = "", account_seq: str = "1", demo_mode: bool = False):
        self.base_url = base_url.rstrip('/')
        self.client_id = client_id
        self.client_secret = client_secret
        self.account_seq = account_seq
        self.demo_mode = demo_mode
        self._access_token: Optional[str] = None
        self._token_expiry: float = 0
        self._session = requests.Session()
        self._session.headers.update({'Content-Type': 'application/json'})
        if demo_mode:
            self.demo_orders = []
            self.demo_holdings = [
                {"symbol": "005930", "name": "삼성전자", "quantity": 50, "avgPrice": 71000, "price": 72500},
                {"symbol": "000660", "name": "SK하이닉스", "quantity": 10, "avgPrice": 180000, "price": 185000},
                {"symbol": "AAPL", "name": "Apple Inc.", "quantity": 5, "avgPrice": 190.00, "price": 195.00},
                {"symbol": "NVDA", "name": "NVIDIA Corp.", "quantity": 3, "avgPrice": 470.00, "price": 480.00}
            ]
            logger.info("데모 모드 활성화 - API 키 없이 테스트 가능")
        logger.info("TossApiClient 초기화 완료 (demo_mode=%s)", demo_mode)
    def _get_token(self) -> str:
        if self.demo_mode:
            return "demo_token_" + str(int(time.time()))
        if self._access_token and time.time() < self._token_expiry:
            return self._access_token
        try:
            response = self._session.post(f"{self.base_url}/oauth2/token", data={'grant_type': 'client_credentials', 'client_id': self.client_id, 'client_secret': self.client_secret}, headers={'Content-Type': 'application/x-www-form-urlencoded'})
            if response.status_code != 200:
                error_data = response.json()
                raise Exception(f"토큰 발급 실패: {error_data.get('error', '')}")
            token_data = response.json()
            self._access_token = token_data['access_token']
            self._token_expiry = time.time() + token_data.get('expires_in', 3600) - 10
            return self._access_token
        except requests.exceptions.RequestException as e:
            raise Exception(f"토큰 발급 네트워크 오류: {e}")
    def _get_headers(self, include_auth: bool = True) -> Dict[str, str]:
        headers = {}
        if include_auth:
            token = self._get_token()
            headers['Authorization'] = f'Bearer {token}'
        headers['X-Tossinvest-Account'] = self.account_seq
        return headers
    def _request(self, method: str, endpoint: str, params: Optional[Dict] = None, json_data: Optional[Dict] = None, include_auth: bool = True) -> Dict[str, Any]:
        if self.demo_mode:
            return self._demo_request(method, endpoint, params, json_data)
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers(include_auth) if include_auth else {}
        try:
            response = self._session.request(method, url, params=params, json=json_data, headers=headers)
            if response.status_code >= 400:
                error_data = {}
                try: error_data = response.json()
                except: pass
                error_msg = f"{response.status_code} {error_data.get('message', response.text)}"
                if response.status_code == 401 and include_auth:
                    self._access_token = None
                    headers = self._get_headers()
                    response = self._session.request(method, url, params=params, json=json_data, headers=headers)
                    if response.status_code >= 400: raise Exception(f"재시도 실패: {response.status_code}")
                else:
                    raise Exception(error_msg)
            result = {}
            try: result = response.json()
            except: result = {"raw": response.text}
            return result
        except requests.exceptions.RequestException as e:
            raise Exception(f"API 요청 실패: {e}")
    def _demo_request(self, method: str, endpoint: str, params: Optional[Dict] = None, json_data: Optional[Dict] = None) -> Dict[str, Any]:
        if endpoint.startswith('/api/v1/market/quotes/'):
            symbol = endpoint.split('/')[-1]
            return self._demo_get_market_price(symbol)
        elif endpoint.startswith('/api/v1/market/candles/'):
            symbol = endpoint.split('/')[4]
            return self._demo_get_candles(symbol, params)
        elif endpoint == '/api/v1/accounts':
            return {"value": [{"accountSeq": self.account_seq, "accountType": "SECURITY", "accountName": f"계좌 {self.account_seq}", "currency": "KRW"}]}
        elif endpoint == '/api/v1/holdings':
            return self._demo_get_holdings()
        elif endpoint == '/api/v1/buying-power':
            return {"value": {"amount": 50000000, "currency": "KRW"}}
        elif endpoint.startswith('/api/v1/sellable-quantity'):
            symbol = params.get('symbol', '') if params else ''
            for h in self.demo_holdings:
                if h["symbol"] == symbol: return {"value": {"quantity": h["quantity"]}}
            return {"value": {"quantity": 0}}
        elif endpoint == '/api/v1/commissions':
            return {"value": {"buyRate": 0.00015, "sellRate": 0.00015, "minCommission": 2500, "maxCommission": 250000}}
        elif endpoint == '/api/v1/orders' and method == 'POST':
            return self._demo_place_order(json_data)
        elif endpoint.startswith('/api/v1/orders/') and endpoint.endswith('/cancel'):
            order_id = endpoint.split('/')[4]
            for order in self.demo_orders:
                if order["orderId"] == order_id: order["status"] = "CANCELLED"
            return {"value": {"orderId": order_id, "status": "CANCELLED"}}
        elif endpoint.startswith('/api/v1/orders/'):
            order_id = endpoint.split('/')[4]
            for order in self.demo_orders:
                if order["orderId"] == order_id: return {"value": order}
            return {"value": {}}
        elif endpoint == '/api/v1/orders':
            status = params.get('status', 'OPEN') if params else 'OPEN'
            orders = [o for o in self.demo_orders if o.get("status") == status]
            return {"value": {"orders": orders}}
        elif endpoint == '/api/v1/conditional-orders' and method == 'POST':
            co_id = f"CO_{int(time.time())}"
            return {"value": {"id": co_id, "symbol": json_data.get("symbol", ""), "side": json_data.get("side", ""), "triggerPrice": json_data.get("triggerPrice", 0), "status": "OPEN"}}
        elif endpoint == '/api/v1/conditional-orders':
            return {"value": {"orders": []}}
        elif endpoint.startswith('/api/v1/conditional-orders/') and method == 'DELETE':
            co_id = endpoint.split('/')[4]
            return {"value": {"id": co_id, "status": "CANCELLED"}}
        else:
            return {"value": {}, "message": "데모 데이터 없음"}
    def _demo_get_market_price(self, symbol: str) -> Dict:
        if symbol not in self.SAMPLE_STOCKS:
            price = random.randint(10000, 500000)
            return {"value": {"symbol": symbol, "price": price, "openPrice": int(price * 0.98), "highPrice": int(price * 1.02), "lowPrice": int(price * 0.97), "prevClosePrice": int(price * 0.99), "priceChangeType": "UP", "volume": random.randint(100000, 5000000)}}
        stock = self.SAMPLE_STOCKS[symbol]
        base_price = stock["price"]
        change_pct = random.uniform(-0.02, 0.02)
        current_price = int(base_price * (1 + change_pct))
        return {"value": {"symbol": symbol, "price": current_price, "openPrice": stock["price"], "highPrice": int(current_price * 1.01), "lowPrice": int(current_price * 0.99), "prevClosePrice": stock["price"], "priceChangeType": "UP" if current_price > stock["price"] else "DOWN", "volume": random.randint(500000, 10000000)}}
    def _demo_get_candles(self, symbol: str, params: Optional[Dict]) -> Dict:
        count = int(params.get('count', 20)) if params else 20
        candles = []
        base_price = self.SAMPLE_STOCKS.get(symbol, {}).get("price", 50000)
        for i in range(count):
            dt = datetime.now() - timedelta(days=count - i)
            open_p = int(base_price * random.uniform(0.98, 1.02))
            close_p = int(open_p * random.uniform(0.97, 1.03))
            candles.append({"datetime": dt.strftime("%Y-%m-%dT%H:%M:%S"), "openingPrice": open_p, "highPrice": max(open_p, close_p) + random.randint(0, 1000), "lowPrice": min(open_p, close_p) - random.randint(0, 1000), "closingPrice": close_p, "volume": random.randint(100000, 5000000)})
        return {"value": {"candles": candles}}
    def _demo_get_holdings(self) -> Dict:
        holdings = []
        for h in self.demo_holdings:
            market_value = h["quantity"] * h["price"]
            cost = h["quantity"] * h["avgPrice"]
            profit_loss = market_value - cost
            holdings.append({"symbol": h["symbol"], "name": h["name"], "quantity": h["quantity"], "avgPrice": h["avgPrice"], "price": h["price"], "marketValue": market_value, "profitLoss": profit_loss, "profitLossRate": (profit_loss / cost * 100) if cost > 0 else 0})
        return {"value": holdings}
    def _demo_place_order(self, json_data: Optional[Dict]) -> Dict:
        if not json_data: return {"value": {}, "message": "데이터 없음"}
        order_id = f"DEMO_{int(time.time())}_{random.randint(1000, 9999)}"
        self.demo_orders.append({"orderId": order_id, "symbol": json_data.get("symbol", ""), "side": json_data.get("side", ""), "orderType": json_data.get("orderType", ""), "quantity": json_data.get("quantity", 0), "price": json_data.get("price", 0), "status": "DONE", "orderedAt": datetime.now().isoformat()})
        return {"value": {"orderId": order_id, "symbol": json_data.get("symbol", ""), "side": json_data.get("side", ""), "orderType": json_data.get("orderType", ""), "quantity": json_data.get("quantity", 0), "price": json_data.get("price", 0), "status": "DONE", "orderedAt": datetime.now().isoformat()}}
    def get_token(self) -> str:
        return self._get_token()
    def get_accounts(self) -> List[Dict]:
        result = self._request('GET', '/api/v1/accounts')
        accounts = []
        if 'value' in result:
            for acc in result['value']:
                accounts.append({'account_seq': acc.get('accountSeq'), 'account_type': acc.get('accountType'), 'account_name': acc.get('accountName'), 'currency': acc.get('currency')})
        return accounts
    def get_holdings(self) -> List[Dict]:
        result = self._request('GET', '/api/v1/holdings')
        holdings = []
        if 'value' in result:
            for item in result['value']:
                holdings.append({'symbol': item.get('symbol'), 'stock_name': item.get('name'), 'quantity': item.get('quantity', 0), 'average_price': item.get('avgPrice', 0), 'current_price': item.get('price', 0), 'market_value': item.get('marketValue', 0), 'profit_loss': item.get('profitLoss', 0), 'profit_loss_rate': item.get('profitLossRate', 0.0)})
        return holdings
    def get_buying_power(self, currency: str = "KRW") -> int:
        result = self._request('GET', '/api/v1/buying-power', params={'currency': currency})
        if 'value' in result: return int(result['value'].get('amount', 0))
        return 0
    def get_sellable_quantity(self, symbol: str) -> int:
        result = self._request('GET', '/api/v1/sellable-quantity', params={'symbol': symbol})
        if 'value' in result: return int(result['value'].get('quantity', 0))
        return 0
    def get_commissions(self, market: str = "KR") -> Dict:
        result = self._request('GET', '/api/v1/commissions', params={'market': market})
        if 'value' in result: return {'buy_rate': result['value'].get('buyRate', 0), 'sell_rate': result['value'].get('sellRate', 0), 'min_commission': result['value'].get('minCommission', 0), 'max_commission': result['value'].get('maxCommission', 0)}
        return {}
    def get_market_price(self, symbol: str) -> Dict:
        result = self._request('GET', f'/api/v1/market/quotes/{symbol}')
        if 'value' in result:
            quote = result['value']
            return {'symbol': symbol, 'current_price': quote.get('price', 0), 'opening_price': quote.get('openPrice', 0), 'high_price': quote.get('highPrice', 0), 'low_price': quote.get('lowPrice', 0), 'previous_close': quote.get('prevClosePrice', 0), 'change': quote.get('priceChangeType', ''), 'volume': quote.get('volume', 0)}
        return {}
    def get_market_candles(self, symbol: str, interval: str = "minute1", count: int = 50) -> List[Dict]:
        result = self._request('GET', f'/api/v1/market/candles/{symbol}', params={'interval': interval, 'count': min(count, 600)})
        candles = []
        if 'value' in result and 'candles' in result['value']:
            for candle in result['value']['candles']:
                candles.append({'datetime': candle.get('datetime'), 'open': candle.get('openingPrice', 0), 'high': candle.get('highPrice', 0), 'low': candle.get('lowPrice', 0), 'close': candle.get('closingPrice', 0), 'volume': candle.get('volume', 0)})
        return candles
    def get_orderbook(self, symbol: str) -> Dict:
        result = self._request('GET', f'/api/v1/market/orderbook/{symbol}')
        if 'value' in result: return {'symbol': symbol, 'ask_orders': result['value'].get('asks', []), 'bid_orders': result['value'].get('bids', [])}
        return {}
    def get_stock_info(self, symbol: str) -> Dict:
        result = self._request('GET', f'/api/v1/stocks/{symbol}')
        if 'value' in result:
            stock = result['value']
            return {'symbol': stock.get('symbol'), 'name': stock.get('name'), 'market': stock.get('market'), 'sector': stock.get('sector'), 'currency': stock.get('currency'), 'shares_outstanding': stock.get('sharesOutstanding', 0)}
        return {}
    def get_price_limits(self, symbol: str) -> Dict:
        result = self._request('GET', f'/api/v1/market/price-limits/{symbol}')
        if 'value' in result:
            limits = result['value']
            return {'upper_limit': limits.get('upperLimitPrice', 0), 'lower_limit': limits.get('lowerLimitPrice', 0)}
        return {}
    def place_order(self, symbol: str, side: str, order_type: str, quantity: int = 0, price: int = 0, order_amount: float = 0.0, time_in_force: str = "DAY", client_order_id: Optional[str] = None) -> Dict:
        if order_type == "LIMIT" and price <= 0: raise ValueError("지정가 주문은 가격을 입력해야 합니다.")
        if order_type == "MARKET" and quantity <= 0 and order_amount <= 0: raise ValueError("시장가 주문은 수량 또는 금액을 입력해야 합니다.")
        order_data = {'symbol': symbol, 'side': side, 'orderType': order_type, 'timeInForce': time_in_force}
        if order_type == "LIMIT": order_data['quantity'] = quantity; order_data['price'] = price
        elif order_type == "MARKET":
            if order_amount > 0: order_data['orderAmount'] = order_amount
            else: order_data['quantity'] = quantity
        if client_order_id: order_data['clientOrderId'] = client_order_id
        result = self._request('POST', '/api/v1/orders', json_data=order_data)
        if 'value' in result:
            order = result['value']
            return {'success': True, 'order_id': order.get('orderId'), 'symbol': symbol, 'side': side, 'order_type': order_type, 'quantity': quantity, 'price': price, 'status': order.get('status', ''), 'ordered_at': order.get('orderedAt')}
        else: return {'success': False, 'error': result.get('message', '주문 실패')}
    def buy_stock(self, symbol: str, quantity: int, price: int, time_in_force: str = "DAY", client_order_id: Optional[str] = None) -> Dict:
        return self.place_order(symbol=symbol, side="BUY", order_type="LIMIT", quantity=quantity, price=price, time_in_force=time_in_force, client_order_id=client_order_id)
    def sell_stock(self, symbol: str, quantity: int, price: int, time_in_force: str = "DAY", client_order_id: Optional[str] = None) -> Dict:
        return self.place_order(symbol=symbol, side="SELL", order_type="LIMIT", quantity=quantity, price=price, time_in_force=time_in_force, client_order_id=client_order_id)
    def buy_market(self, symbol: str, quantity: int) -> Dict:
        return self.place_order(symbol=symbol, side="BUY", order_type="MARKET", quantity=quantity)
    def sell_market(self, symbol: str, quantity: int) -> Dict:
        return self.place_order(symbol=symbol, side="SELL", order_type="MARKET", quantity=quantity)
    def cancel_order(self, order_id: str) -> Dict:
        result = self._request('POST', f'/api/v1/orders/{order_id}/cancel')
        if 'value' in result: return {'success': True, 'order_id': order_id, 'status': result['value'].get('status', '')}
        else: return {'success': False, 'error': result.get('message', '취소 실패')}
    def get_order(self, order_id: str) -> Dict:
        result = self._request('GET', f'/api/v1/orders/{order_id}')
        if 'value' in result:
            order = result['value']
            return {'order_id': order.get('orderId'), 'symbol': order.get('symbol'), 'side': order.get('side'), 'order_type': order.get('orderType'), 'quantity': order.get('quantity', 0), 'price': order.get('price', 0), 'executed_quantity': order.get('executedQuantity', 0), 'executed_price': order.get('executedPrice', 0), 'status': order.get('status'), 'ordered_at': order.get('orderedAt')}
        return {}
    def get_orders(self, status: str = "OPEN", page_size: int = 20) -> List[Dict]:
        result = self._request('GET', '/api/v1/orders', params={'status': status, 'pageSize': page_size})
        orders = []
        if 'value' in result and 'orders' in result['value']:
            for order in result['value']['orders']:
                orders.append({'order_id': order.get('orderId'), 'symbol': order.get('symbol'), 'side': order.get('side'), 'order_type': order.get('orderType'), 'quantity': order.get('quantity', 0), 'price': order.get('price', 0), 'status': order.get('status'), 'ordered_at': order.get('orderedAt')})
        return orders
    def create_conditional_order(self, symbol: str, side: str, trigger_price: int, order_type: str = "LIMIT", price: int = 0, quantity: int = 0) -> Dict:
        order_data = {'symbol': symbol, 'side': side, 'triggerPrice': trigger_price, 'orderType': order_type}
        if order_type == "LIMIT": order_data['price'] = price
        order_data['quantity'] = quantity
        result = self._request('POST', '/api/v1/conditional-orders', json_data=order_data)
        if 'value' in result:
            co = result['value']
            return {'success': True, 'conditional_order_id': co.get('id'), 'symbol': symbol, 'trigger_price': trigger_price, 'status': co.get('status', '')}
        else: return {'success': False, 'error': result.get('message', '조건주문 실패')}
    def get_conditional_orders(self, status: str = "OPEN") -> List[Dict]:
        result = self._request('GET', '/api/v1/conditional-orders', params={'status': status})
        orders = []
        if 'value' in result and 'orders' in result['value']:
            for co in result['value']['orders']:
                orders.append({'id': co.get('id'), 'symbol': co.get('symbol'), 'side': co.get('side'), 'trigger_price': co.get('triggerPrice', 0), 'status': co.get('status')})
        return orders
    def cancel_conditional_order(self, conditional_order_id: str) -> Dict:
        result = self._request('DELETE', f'/api/v1/conditional-orders/{conditional_order_id}')
        if 'value' in result: return {'success': True, 'id': conditional_order_id}
        else: return {'success': False, 'error': result.get('message', '취소 실패')}
    def get_transactions(self, page_size: int = 20) -> List[Dict]:
        result = self._request('GET', '/api/v1/transactions', params={'pageSize': page_size})
        transactions = []
        if 'value' in result and 'transactions' in result['value']:
            for tx in result['value']['transactions']:
                transactions.append({'id': tx.get('id'), 'type': tx.get('type'), 'symbol': tx.get('symbol'), 'amount': tx.get('amount', 0), 'datetime': tx.get('dateTime')})
        return transactions
    def close(self):
        self._session.close()
        logger.info("API 클라이언트 세션 종료")