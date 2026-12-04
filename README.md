<div align="center">

# 🦴 posture_alert

### 자세를 고치는 Win95 알림 친구들

일하는 동안 30분마다 나타나서, 앉은 자세를 바꾸라고 잔소리합니다.

[![Latest Release](https://img.shields.io/github/v/release/JiwonLee42/posture_alert?label=Latest%20Release)](https://github.com/JiwonLee42/posture_alert/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/JiwonLee42/posture_alert/total?label=Downloads)](https://github.com/JiwonLee42/posture_alert/releases)

<img src="docs/screenshots/card_v2.png" width="420" alt="척추수술3000 알림 화면">

**알림은 옛날 창처럼, 캐릭터는 화면 위에서 살아 움직이게.**

</div>

---

## Pick your alert

<div align="center">

| 🦴 척추수술3000 | 🪑 다리길이 짝짝이 |
|---|---|
| 자세·눈·스트레칭을 순서대로 알림 | 다리 꼬지 말라고 계속 잔소리 |
| 동작을 하면 가상의 수술비 할인 | 악동뮤지션이 모니터를 좌우로 이동 |
| [Windows 다운로드](https://github.com/JiwonLee42/posture_alert/releases/latest/download/posture-alert-windows.zip) | [Windows 다운로드](https://github.com/JiwonLee42/posture_alert/releases/latest/download/leg-cross-alert-windows.zip) |
| [macOS 다운로드](https://github.com/JiwonLee42/posture_alert/releases/latest/download/posture-alert-macos.zip) | [macOS 다운로드](https://github.com/JiwonLee42/posture_alert/releases/latest/download/leg-cross-alert-macos.zip) |

</div>

## 🦴 척추수술3000

> 눈 쉬기 → 턱 당기기 → 어깨 펴기 → 목 풀기 → 허리 세우기 → 일어나기

Win95 에러창 같은 알림을 보고 동작을 완료하면 가상의 수술비가 줄어듭니다. 트레이에서 오늘의 영수증과 다음 알림을 확인할 수 있습니다.

<div align="center">

| 처음 실행 | 알림 | 완료 |
|---|---|---|
| ![](docs/screenshots/onboarding_pick_v2.png) | ![](docs/screenshots/card_v2.png) | ![](docs/screenshots/done_v2.png) |

</div>

## 🪑 다리길이 짝짝이

알림 프레임은 화면 중앙에 고정되고, 악동뮤지션이 모니터 위를 좌우로 이동합니다. `알겠어요`를 누르면 멈추고 현재 위치를 기억합니다.

<div align="center">
<img src="leg-cross-alert/src/leg_cross_alert/assets/leg_cross_poster.png" width="360" alt="다리길이 짝짝이 포스터">
</div>

### 이런 점이 있습니다

- 30분마다 알림
- 첫 실행 화면과 트레이 메뉴에서 자동 시작 설정
- 다른 창을 눌러도 알림 유지
- 단일 실행 잠금 + SQLite 주기 락

## 🚀 설치와 실행

### 다운로드

각 버전의 Windows/macOS 링크를 위 표에서 선택하세요.

### 소스에서 실행

```bash
uv run posture-alert
uv run --project leg-cross-alert leg-cross-alert
```

로컬에서 다리길이 짝짝이를 10초마다 확인하려면:

```bash
LEG_CROSS_INTERVAL_SECONDS=10 uv run --project leg-cross-alert leg-cross-alert
```

## ❓ 자주 묻는 질문

**자동 시작은 어디서 설정하나요?**

첫 실행 화면 또는 트레이 메뉴의 `전원 켤 때 자동 시작`에서 설정합니다.

**두 앱을 동시에 실행할 수 있나요?**

네. 두 앱은 서로 다른 앱이며, 각 앱 내부에서는 중복 실행을 막습니다.

**데이터가 서버로 전송되나요?**

아니요. 기록과 설정은 컴퓨터에 로컬로 저장됩니다.

## 🛠 개발

```bash
uv sync --dev
uv run pytest -q
```

