# 다리길이 짝짝이

다리 꼬지 말라는 메시지를 과하게 알려주는 독립 트레이 앱입니다.

## 설명

- 30분마다 `다리길이 짝짝이` 알림
- 중앙에 고정된 Win95 스타일 알림 프레임
- 모니터 위를 좌우로 움직이는 누끼 캐릭터
- `알겠어요`를 누를 때까지 알림 유지
- 자동 시작, 단일 실행 잠금, SQLite 주기 락 지원

## 다운로드

- [Windows 다운로드](https://github.com/JiwonLee42/posture_alert/releases/latest/download/leg-cross-alert-windows.zip)
- [macOS 다운로드](https://github.com/JiwonLee42/posture_alert/releases/latest/download/leg-cross-alert-macos.zip)

## 자주 묻는 질문

**자동 시작은 어디서 설정하나요?**

첫 실행 화면 또는 트레이 메뉴에서 설정합니다.

**알림 주기를 줄여 테스트하려면 어떻게 하나요?**

```bash
LEG_CROSS_INTERVAL_SECONDS=10 uv run --project leg-cross-alert leg-cross-alert
```

**소스에서 실행하려면 어떻게 하나요?**

```bash
uv run --project leg-cross-alert leg-cross-alert
```
