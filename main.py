#!/usr/bin/env python3
"""
토스증권 주식 트레이더 - CLI 인터페이스

사용법:
    python main.py [명령] [옵션]

명령:
    price <종목코드>      현재가 조회
    candles <종목코드>    캔들 차트 조회
    buy <종목> <수량> <가격>  지정가 매수
    sell <종목> <수량> <가격> 지정가 매도
    market-buy <종목> <수량> 시장가 매수
    market-sell <종목> <수량> 시장가 매도
    cancel <주문ID>       주문 취소
    holdings              보유 종목 조회
    account               계좌 정보 조회
    orders                미체결 주문 조회
    history               주문 내역 조회
    commissions           수수료 정보 조회
    conditional           조건주문 목록
    help                  도움말

예시:
    python main.py price 005930
    python main.py buy 005930 10 65000
    python main.py sell 005930 10 68000
    python main.py holdings
    python main.py account
"""
import sys, os, json, logging
from datetime import datetime
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from toss_trader import TossTrader

def load_config(config_path: str = None) -> dict:
    if config_path is None:
        possible_paths = [os.path.join(os.path.dirname(__file__), 'configs', 'config.json'), os.path.expanduser('~/.toss-trader/config.json')]
        for path in possible_paths:
            if os.path.exists(path):
                config_path = path
                break
    if config_path and os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"credentials": {"client_id": "", "client_secret": "", "account_seq": "1"}}

def is_demo_mode(args: list) -> bool:
    return '--demo' in args

def print_header(title: str):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def print_table(headers: list, rows: list):
    if not rows:
        print("  데이터가 없습니다.")
        return
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))
    header_line = "  " + " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
    print(header_line)
    print("  " + "-+-".join("-" * w for w in col_widths))
    for row in rows:
        line = "  " + " | ".join(str(cell).ljust(col_widths[i]) for i, cell in enumerate(row))
        print(line)

def is_us_stock(symbol: str) -> bool:
    return symbol.isalpha() and len(symbol) <= 5

def cmd_price(trader: TossTrader, symbol: str):
    try:
        info = trader.get_market_price(symbol)
        is_us = is_us_stock(symbol)
        if is_us:
            print_header(f"[시세] {info.symbol} 현재가 (USD)")
            print(f"  종목 코드 : {info.symbol}")
            print(f"  현재가    : ${info.current_price:.2f}")
        else:
            print_header(f"[시세] {info.symbol} 현재가")
            print(f"  종목 코드 : {info.symbol}")
            print(f"  현재가    : {trader.format_price(info.current_price)}")
        if info.previous_close > 0:
            change_pct = (info.price_change / info.previous_close) * 100
            sign = "+" if info.price_change >= 0 else ""
            currency = "$" if is_us else "원"
            print(f"  전일 대비 : {sign}{abs(info.price_change):,.2f}{currency} ({sign}{change_pct:.2f}%)")
        print(f"  등락       : {info.change}")
        print(f"  거래량     : {info.volume:,}주")
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_candles(trader: TossTrader, symbol: str, interval: str = "minute1", count: int = 20):
    try:
        candles = trader.get_market_candles(symbol, interval, count)
        if not candles:
            print("  캔들 데이터가 없습니다.")
            return
        print_header(f"[캔들] {symbol} ({interval})")
        headers = ["시간", "시가", "고가", "저가", "종가", "거래량"]
        rows = []
        for c in candles:
            dt = str(c.get('datetime', ''))[:16] if c.get('datetime') else '-'
            rows.append([dt, f"{c.get('open', 0):,}", f"{c.get('high', 0):,}", f"{c.get('low', 0):,}", f"{c.get('close', 0):,}", f"{c.get('volume', 0):,}"])
        print_table(headers, rows)
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_buy(trader: TossTrader, symbol: str, quantity: int, price: int):
    try:
        current = trader.get_market_price(symbol)
        print(f"  현재가: {trader.format_price(current.current_price)}")
        result = trader.buy(symbol, quantity, price)
        if result.order_id:
            print_header("✅ 매수 주문 성공")
            print(f"  주문 ID   : {result.order_id}")
            print(f"  종목      : {symbol}")
            print(f"  수량      : {quantity:,}주")
            print(f"  가격      : {trader.format_price(price)}")
            print(f"  상태      : {result.status}")
        else:
            print_header("❌ 매수 주문 실패")
            print(f"  에러      : {result.message}")
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_sell(trader: TossTrader, symbol: str, quantity: int, price: int):
    try:
        current = trader.get_market_price(symbol)
        print(f"  현재가: {trader.format_price(current.current_price)}")
        result = trader.sell(symbol, quantity, price)
        if result.order_id:
            print_header("✅ 매도 주문 성공")
            print(f"  주문 ID   : {result.order_id}")
            print(f"  종목      : {symbol}")
            print(f"  수량      : {quantity:,}주")
            print(f"  가격      : {trader.format_price(price)}")
            print(f"  상태      : {result.status}")
        else:
            print_header("❌ 매도 주문 실패")
            print(f"  에러      : {result.message}")
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_market_buy(trader: TossTrader, symbol: str, quantity: int):
    try:
        result = trader.buy_market(symbol, quantity)
        if result.order_id:
            print_header("✅ 시장가 매수 성공")
            print(f"  주문 ID   : {result.order_id}")
            print(f"  종목      : {symbol}")
            print(f"  수량      : {quantity:,}주")
            print(f"  상태      : {result.status}")
        else:
            print_header("❌ 시장가 매수 실패")
            print(f"  에러      : {result.message}")
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_market_sell(trader: TossTrader, symbol: str, quantity: int):
    try:
        result = trader.sell_market(symbol, quantity)
        if result.order_id:
            print_header("✅ 시장가 매도 성공")
            print(f"  주문 ID   : {result.order_id}")
            print(f"  종목      : {symbol}")
            print(f"  수량      : {quantity:,}주")
            print(f"  상태      : {result.status}")
        else:
            print_header("❌ 시장가 매도 실패")
            print(f"  에러      : {result.message}")
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_cancel(trader: TossTrader, order_id: str):
    try:
        result = trader.cancel_order(order_id)
        if result:
            print_header("✅ 주문 취소 성공")
            print(f"  주문 ID   : {order_id}")
        else:
            print_header("❌ 주문 취소 실패")
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_holdings(trader: TossTrader):
    try:
        holdings = trader.get_holdings()
        if not holdings:
            print("  보유 종목이 없습니다.")
            return
        kr_holdings = [h for h in holdings if not is_us_stock(h.symbol)]
        us_holdings = [h for h in holdings if is_us_stock(h.symbol)]
        if kr_holdings:
            print_header("🇰🇷 국내 주식")
            headers_kr = ["종목코드", "종목명", "수량", "평균매수가", "현재가", "평가금액", "손익"]
            rows_kr = []
            total_value_kr = 0
            total_pl_kr = 0
            for h in kr_holdings:
                pl_sign = "+" if h.profit_loss >= 0 else ""
                rows_kr.append([h.symbol, h.stock_name or '-', f"{h.quantity:,}", f"{h.average_price:,}원", f"{h.current_price:,}원", f"{h.market_value:,}원", f"{pl_sign}{h.profit_loss:,}원 ({pl_sign}{h.profit_loss_rate:.2f}%)"])
                total_value_kr += h.market_value
                total_pl_kr += h.profit_loss
            print_table(headers_kr, rows_kr)
            print(f"\n  국내 총 평가금액: {total_value_kr:,}원")
            pl_sign = "+" if total_pl_kr >= 0 else ""
            print(f"  국내 총 손익    : {pl_sign}{total_pl_kr:,}원")
        if us_holdings:
            print_header("🇺🇸 미국 주식 (USD)")
            headers_us = ["티커", "종목명", "수량", "평균매수가($)", "현재가($)", "평가금액($)", "손익"]
            rows_us = []
            total_value_us = 0
            total_pl_us = 0
            for h in us_holdings:
                pl_sign = "+" if h.profit_loss >= 0 else ""
                rows_us.append([h.symbol, h.stock_name or '-', f"{h.quantity}", f"${h.average_price:.2f}", f"${h.current_price:.2f}", f"${h.market_value:.2f}", f"{pl_sign}${abs(h.profit_loss):.2f} ({pl_sign}{h.profit_loss_rate:.2f}%)"])
                total_value_us += h.market_value
                total_pl_us += h.profit_loss
            print_table(headers_us, rows_us)
            print(f"\n  미국 총 평가금액: ${total_value_us:.2f}")
            pl_sign = "+" if total_pl_us >= 0 else ""
            print(f"  미국 총 손익    : {pl_sign}${abs(total_pl_us):.2f}")
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_account(trader: TossTrader):
    try:
        info = trader.get_account_info()
        print_header("🏦 계좌 정보")
        print(f"  계좌번호   : {info.account_seq}")
        print(f"  매수가능금액: {trader.format_price(info.buying_power)}")
        print(f"  총 평가금액 : {trader.format_price(info.total_market_value)}")
        pl_sign = "+" if info.total_profit_loss >= 0 else ""
        print(f"  총 손익    : {pl_sign}{info.total_profit_loss:,}원 ({pl_sign}{info.total_profit_loss_rate:.2f}%)")
        commissions = trader.get_commissions()
        print_header("💰 수수료 정보 (국내)")
        print(f"  매수 수수료: {commissions.buy_rate * 100:.4f}%")
        print(f"  매도 수수료: {commissions.sell_rate * 100:.4f}%")
        print(f"  최소 수수료: {trader.format_price(commissions.min_commission)}")
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_orders(trader: TossTrader):
    try:
        orders = trader.get_open_orders()
        if not orders:
            print("  미체결 주문이 없습니다.")
            return
        print_header("📋 미체결 주문")
        headers = ["주문ID", "종목", "방향", "유형", "수량", "가격", "상태"]
        rows = []
        for o in orders:
            rows.append([o.order_id[:12] + '...' if len(o.order_id) > 12 else o.order_id, o.symbol, o.side, o.order_type, f"{o.quantity:,}", f"{o.price:,}", o.status or '-'])
        print_table(headers, rows)
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_history(trader: TossTrader):
    try:
        orders = trader.get_order_history()
        if not orders:
            print("  주문 내역이 없습니다.")
            return
        print_header("📜 주문 내역")
        headers = ["주문ID", "종목", "방향", "유형", "수량", "가격", "체결상태"]
        rows = []
        for o in orders:
            rows.append([o.order_id[:12] + '...' if len(o.order_id) > 12 else o.order_id, o.symbol, o.side, o.order_type, f"{o.quantity:,}", f"{o.price:,}", o.status or '-'])
        print_table(headers, rows)
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_commissions(trader: TossTrader):
    try:
        info = trader.get_commissions()
        print_header("💰 매매 수수료")
        print(f"  매수 수수료율 : {info.buy_rate * 100:.4f}%")
        print(f"  매도 수수료율 : {info.sell_rate * 100:.4f}%")
        print(f"  최소 수수료   : {trader.format_price(info.min_commission)}")
        print(f"  최대 수수료   : {trader.format_price(info.max_commission)}")
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_conditional(trader: TossTrader):
    try:
        orders = trader.get_conditional_orders()
        if not orders:
            print("  조건주문이 없습니다.")
            return
        print_header("⚡ 조건주문")
        headers = ["ID", "종목", "방향", "발동가격", "상태"]
        rows = []
        for o in orders:
            rows.append([str(o.get('id', ''))[:12], o.get('symbol', ''), o.get('side', ''), f"{o.get('trigger_price', 0):,}", o.get('status', '')])
        print_table(headers, rows)
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_buy_usd(trader: TossTrader, symbol: str, amount_usd: float):
    try:
        price_info = trader.get_market_price(symbol)
        print(f"  현재가: ${price_info.current_price:.2f}")
        result = trader.buy_usd(symbol, amount_usd)
        if result.order_id:
            print_header("✅ 미국 주식 매수 성공")
            print(f"  종목      : {symbol}")
            print(f"  주문금액  : ${amount_usd:.2f}")
            print(f"  현재가    : ${price_info.current_price:.2f}")
            estimated_shares = amount_usd / price_info.current_price if price_info.current_price > 0 else 0
            print(f"  예상 수량 : {estimated_shares:.4f}주")
            print(f"  상태      : {result.status}")
        else:
            print_header("❌ 매수 실패")
            print(f"  에러      : {result.message}")
    except Exception as e:
        print(f"  [에러] {e}")

def cmd_sell_fractional(trader: TossTrader, symbol: str, quantity: float):
    try:
        price_info = trader.get_market_price(symbol)
        print(f"  현재가: ${price_info.current_price:.2f}")
        result = trader.sell_fractional(symbol, quantity)
        if result.order_id:
            print_header("✅ 미국 주식 매도 성공")
            print(f"  종목      : {symbol}")
            print(f"  수량      : {quantity}주")
            print(f"  현재가    : ${price_info.current_price:.2f}")
            estimated_proceeds = quantity * price_info.current_price
            print(f"  예상 수령 : ${estimated_proceeds:.2f}")
            print(f"  상태      : {result.status}")
        else:
            print_header("❌ 매도 실패")
            print(f"  에러      : {result.message}")
    except Exception as e:
        print(f"  [에러] {e}")

def show_help():
    help_text = """
토스증권 주식 트레이더 CLI

사용법:
  python main.py [옵션] [명령] [인자...]

옵션:
  --demo              데모 모드 (API 키 없이 테스트)

명령어:
  price <종목코드>              현재가 조회
      예: python main.py price 005930
  candles <종목코드> [간격] [개수]  캔들 차트 조회
      예: python main.py candles 005930 minute5 20
  buy <종목> <수량> <가격>       지정가 매수
      예: python main.py buy 005930 10 65000
  sell <종목> <수량> <가격>      지정가 매도
      예: python main.py sell 005930 10 68000
  market-buy <종목> <수량>       시장가 매수
      예: python main.py market-buy 005930 10
  market-sell <종목> <수량>      시장가 매도
      예: python main.py market-sell 005930 10
  cancel <주문ID>                주문 취소
      예: python main.py cancel abc123def456
  holdings                      보유 종목 조회
      예: python main.py holdings
  account                       계좌 정보 조회
      예: python main.py account
  orders                        미체결 주문 조회
      예: python main.py orders
  history                       주문 내역 조회
      예: python main.py history
  commissions                   수수료 정보 조회
      예: python main.py commissions
  conditional                   조건주문 목록
      예: python main.py conditional
  # 미국 주식 (USD)
  buy-usd <종목> <달러금액>       금액 기반 매수
      예: python main.py --demo buy-usd AAPL 100
  sell-frac <종목> <수량>         소수점 매도
      예: python main.py --demo sell-frac NVDA 1.5

설정 파일: configs/config.json
  - client_id, client_secret, account_seq 설정 필요
"""
    print(help_text)

def main():
    logging.basicConfig(level=logging.WARNING, format='%(asctime)s | %(levelname)-8s | %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    if len(sys.argv) < 2:
        show_help()
        return
    demo_mode = False
    args_start = 1
    if sys.argv[1] == '--demo':
        demo_mode = True
        args_start = 2
    command = sys.argv[args_start].lower()
    if demo_mode:
        print("[DEMO MODE] API 키 없이 테스트 가능")
        print("  실제 API 호출 대신 샘플 데이터 사용")
        print()
    config = load_config()
    creds = config.get('credentials', {})
    client_id = creds.get('client_id', '')
    client_secret = creds.get('client_secret', '')
    account_seq = creds.get('account_seq', '1')
    if not demo_mode and (not client_id or not client_secret):
        print("⚠️  설정 파일(configs/config.json)에 API 키를 입력해주세요.")
        print("   https://home.tossinvest.com/ko/open-api 에서 API Key 발급")
        print()
        print("  또는 데모 모드로 테스트하세요: python main.py --demo price 005930")
        return
    try:
        trader = TossTrader(client_id=client_id, client_secret=client_secret, account_seq=account_seq, demo_mode=demo_mode)
    except Exception as e:
        print(f"❌ 트레이더 초기화 실패: {e}")
        return
    try:
        if command == "price":
            if len(sys.argv) < args_start + 2:
                print("종목 코드를 입력해주세요.")
                return
            cmd_price(trader, sys.argv[args_start + 1])
        elif command == "candles":
            symbol = sys.argv[args_start + 1] if len(sys.argv) > args_start + 1 else ""
            interval = sys.argv[args_start + 2] if len(sys.argv) > args_start + 2 else "minute1"
            count = int(sys.argv[args_start + 3]) if len(sys.argv) > args_start + 3 else 20
            cmd_candles(trader, symbol, interval, count)
        elif command == "buy":
            if len(sys.argv) < args_start + 4:
                print("사용법: buy <종목> <수량> <가격>")
                return
            cmd_buy(trader, sys.argv[args_start + 1], int(sys.argv[args_start + 2]), int(sys.argv[args_start + 3]))
        elif command == "sell":
            if len(sys.argv) < args_start + 4:
                print("사용법: sell <종목> <수량> <가격>")
                return
            cmd_sell(trader, sys.argv[args_start + 1], int(sys.argv[args_start + 2]), int(sys.argv[args_start + 3]))
        elif command == "market-buy":
            if len(sys.argv) < args_start + 3:
                print("사용법: market-buy <종목> <수량>")
                return
            cmd_market_buy(trader, sys.argv[args_start + 1], int(sys.argv[args_start + 2]))
        elif command == "market-sell":
            if len(sys.argv) < args_start + 3:
                print("사용법: market-sell <종목> <수량>")
                return
            cmd_market_sell(trader, sys.argv[args_start + 1], int(sys.argv[args_start + 2]))
        elif command == "cancel":
            if len(sys.argv) < args_start + 2:
                print("주문 ID를 입력해주세요.")
                return
            cmd_cancel(trader, sys.argv[args_start + 1])
        elif command == "holdings":
            cmd_holdings(trader)
        elif command == "account":
            cmd_account(trader)
        elif command == "orders":
            cmd_orders(trader)
        elif command == "history":
            cmd_history(trader)
        elif command == "commissions":
            cmd_commissions(trader)
        elif command == "conditional":
            cmd_conditional(trader)
        elif command == "buy-usd":
            if len(sys.argv) < args_start + 3:
                print("사용법: buy-usd <종목> <달러금액>")
                return
            cmd_buy_usd(trader, sys.argv[args_start + 1], float(sys.argv[args_start + 2]))
        elif command == "sell-frac":
            if len(sys.argv) < args_start + 3:
                print("사용법: sell-frac <종목> <수량>")
                return
            cmd_sell_fractional(trader, sys.argv[args_start + 1], float(sys.argv[args_start + 2]))
        elif command in ("help", "--help", "-h"):
            show_help()
        else:
            print(f"알 수 없는 명령어: {command}")
    finally:
        trader.close()

if __name__ == "__main__":
    main()