# ⚡ 토스 트레이더 (Toss Trader)

토스 증권 기반 **오버레이 트레이딩 인터페이스** - API 키 없이 바로 사용!

## 🚀 바로 사용하기

### 가장 간단히

1. [dist/overlay.html](https://github.com/imceooo/toss-trader/blob/main/dist/overlay.html) 파일 열기
2. **`Raw` 버튼 클릭** → 새 창에서 바로 사용

### 모바일

1. Raw 링크 복사
2. 모바일 브라우저 붙여넣기
3. **홈 화면 추가** → 아이콘으로 바로 실행

### 로컬

```bash
cd dist
python -m http.server 8080
# http://localhost:8080/overlay.html 접속
```

## ✨ 기능

- **한국 주식 + 미국 주식** 지원
- **API 키 불필요** (Demo Mode 내장)
- **오버레이 UI** - 다른 앱 위에 겹쳐서 사용 가능
- **실시간 가격 변동** (3초마다 업데이트)
- **주문 시뮬레이션** - 매수/매도 가능
- **보유 종목 손익 확인**
- **계정 요약** (평가액, 수익률, 구매가능금액)
- **종목 검색** - 코드 또는 이름으로 검색
- **토스(Tapp) 딥링크** - 토스 앱으로 바로 이동

## 📊 정확도 (Demo Mode)

| 항목 | 정확도 |
|------|--------|
| 가격 표시 | ✅ 기본가 기준 ±2% 내외 |
| 주문 계산 | ✅ 100% 정확 |
| 손익 계산 | ✅ 100% 정확 |
| 실시간 변동 | ✅ 0.3% micro-change/tick |
| 종목 검색 | ✅ 100% 정확 |

## ⌨️ 단축키

- `⚡` (FAB 버튼) - 오버레이 토글
- `ESC` - 닫기
- `/` - 검색 바 포커스

## 🔗 링크

- **Live**: https://github.com/imceooo/toss-trader/blob/main/dist/overlay.html