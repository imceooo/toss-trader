"""
예제 1: 기본 사용법 - 시세 조회 및 주문
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from toss_trader import TossTrader
def main():
    trader = TossTrader(demo_mode=True)
    try:
        print("=== 시세 조회 ===")
        symbol = "005930"
        price_info = trader.get_market_price(symbol)
        print(f"종목: {symbol}")
        print(f"현재가: {trader.format_price(price_info.current_price)}")
        if price_info.previous_close > 0:
            change_pct = (price_info.price_change / price_info.previous_close) * 100
            sign = "+" if price_info.price_change >= 0 else ""
            print(f"전일 대비: {sign}{price_info.price_change:,}원 ({sign}{change_pct:.2f}%)")
        print("\n=== 5 분봉 캔들 ===")
        candles = trader.get_market_candles(symbol, interval="minute5", count=10)
        for c in candles:
            dt = str(c.get('datetime', ''))[:16] if c.get('datetime') else '-'
            print(f"{dt} | 종가: {c.get('close', 0):,} 원 | 거래량: {c.get('volume', 0):,}")
        print("\n=== 계좌 정보 ===")
        buying_power = trader.get_buying_power()
        print(f"매수 가능 금액: {trader.format_price(buying_power)}")
        holdings = trader.get_holdings()
        if holdings:
            print("\n보유 종목:")
            for h in holdings:
                print(f"  {h.stock_name} ({h.symbol}): {h.quantity:,} 주")
        else:
            print("보유 종목 없음")
        order_price = int(price_info.current_price * 0.99) if price_info.current_price > 0 else 65000
        quantity = 10
        print(f"\n=== 주문 예시 ===")
        print(f"매수: {symbol} {quantity:,} 주 @ {order_price:,} 원")
        result = trader.buy(symbol, quantity, order_price)
        if result.order_id:
            print(f"✅ 주문 성공! 주문 ID: {result.order_id}")
            print(f"   상태: {result.status}")
        else:
            print(f"❌ 주문 실패: {result.message}")
    finally:
        trader.close()
if __name__ == "__main__":
    main()