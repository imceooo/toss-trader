"""
예제 2: 자동 매매 - 이동평균 크로스오버 전략
"""
import sys, os, time
from datetime import datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from toss_trader import TossTrader
from toss_trader.strategies import MovingAverageCrossoverStrategy
def run_backtest(trader: TossTrader, symbol: str):
    print(f"\n{'='*60}")
    print(f"  📊 {symbol} 이동평균 크로스오버 백테스트")
    print(f"{'='*60}\n")
    strategy = MovingAverageCrossoverStrategy(short_period=5, long_period=20, buy_quantity=10)
    candles = trader.get_market_candles(symbol, interval="day", count=60)
    if len(candles) < 25:
        print("데이터가 부족합니다. (최소 25 개 캔들 필요)")
        return
    print(f"총 {len(candles)} 개의 캔들 데이터 분석")
    cash = 1000000
    position = 0
    trades = []
    for i, candle in enumerate(candles):
        bar_data = {'symbol': symbol, 'close': candle.get('close', 0), 'open': candle.get('open', 0), 'high': candle.get('high', 0), 'low': candle.get('low', 0), 'volume': candle.get('volume', 0)}
        signal = strategy.on_bar(bar_data)
        if signal:
            current_price = bar_data['close']
            if signal.action == "BUY" and position == 0:
                buy_cost = current_price * signal.quantity
                if cash >= buy_cost:
                    cash -= buy_cost
                    position += signal.quantity
                    trades.append({'type': 'BUY', 'price': current_price, 'quantity': signal.quantity, 'reason': signal.reason, 'datetime': candle.get('datetime')})
                    print(f"🟢 매수 신호: {current_price:,} 원 | {signal.reason}")
            elif signal.action == "SELL" and position > 0:
                sell_proceeds = current_price * position
                cash += sell_proceeds
                trades.append({'type': 'SELL', 'price': current_price, 'quantity': position, 'reason': signal.reason, 'datetime': candle.get('datetime')})
                print(f"🔴 매도 신호: {current_price:,} 원 | {signal.reason}")
                position = 0
    final_candle = candles[-1] if candles else None
    current_price = final_candle.get('close', 0) if final_candle else 0
    print(f"\n{'='*60}")
    print(f"  📈 백테스트 결과")
    print(f"{'='*60}\n")
    portfolio_value = cash + (position * current_price)
    initial_capital = 1000000
    profit_loss = portfolio_value - initial_capital
    profit_rate = (profit_loss / initial_capital) * 100
    print(f"초기 자본금 : {initial_capital:,} 원")
    print(f"최종 가치   : {portfolio_value:,} 원")
    print(f"손익       : {profit_loss:+,} 원 ({profit_rate:+.2f}%)")
    buy_trades = [t for t in trades if t['type'] == 'BUY']
    sell_trades = [t for t in trades if t['type'] == 'SELL']
    print(f"\n거래 횟수   : {len(trades)} 회 (매수 {len(buy_trades)} 회, 매도 {len(sell_trades)} 회)")
def run_live_monitoring(trader: TossTrader, symbol: str, interval_seconds: int = 60):
    print(f"\n{'='*60}")
    print(f"  🔄 {symbol} 실시간 모니터링 시작")
    print(f"  체크 간격: {interval_seconds} 초")
    print(f"  종료: Ctrl+C")
    print(f"{'='*60}\n")
    strategy = MovingAverageCrossoverStrategy(short_period=5, long_period=20, buy_quantity=10)
    candles = trader.get_market_candles(symbol, interval="minute5", count=30)
    for candle in candles:
        bar_data = {'symbol': symbol, 'close': candle.get('close', 0)}
        strategy.on_bar(bar_data)
    print("초기 데이터 로딩 완료. 모니터링 시작...\n")
    try:
        while True:
            price_info = trader.get_market_price(symbol)
            bar_data = {'symbol': symbol, 'close': price_info.current_price}
            signal = strategy.on_bar(bar_data)
            if signal:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] 📢 {signal.action} 신호! {trader.format_price(signal.price)} | {signal.reason}")
            time.sleep(interval_seconds)
    except KeyboardInterrupt:
        print("\n\n모니터링 종료됨.")
def main():
    trader = TossTrader(demo_mode=True)
    try:
        symbol = "005930"
        print("1. 백테스트")
        print("2. 실시간 모니터링")
        choice = input("\n선택하세요 (1/2): ").strip()
        if choice == "1": run_backtest(trader, symbol)
        elif choice == "2":
            interval = input("체크 간격 (초, 기본 60): ").strip()
            interval_seconds = int(interval) if interval.isdigit() else 60
            run_live_monitoring(trader, symbol, interval_seconds)
        else: print("잘못된 선택입니다.")
    finally:
        trader.close()
if __name__ == "__main__":
    main()