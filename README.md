# KISA 기반 Windows 클리너 / 보안 진단기

React 대시보드와 로컬 FastAPI EXE를 `http://localhost:3000`로 연결하는 Windows 클리너/보안 진단기 예제입니다.
KISA 2019년 2분기 사이버 위협 동향 보고서의 주요 항목을 내부 룰셋으로 구조화해, 시스템 스캔 결과와 비교한 보안 권고를 제공합니다.

## 구조

- `frontend/`: React + Tailwind CSS 대시보드
- `backend/`: FastAPI 로컬 API 및 PyInstaller 대상 앱
- `rules/kisa_2019_q2_rules.json`: KISA 기반 진단 룰셋

## 주요 기능

- EXE 실행 시 FastAPI 로컬 서버 구동
- 브라우저 대시보드 자동 오픈
- `/scan`: Windows 상태 수집
- `/rules`: KISA 기반 보안 룰셋 반환
- `/recommend`: 스캔 결과와 룰셋 비교 후 위험도/권고 생성
- `/cleanup`: dry-run 기본 정리, 위험 항목 보호
- 비Windows 환경용 mock 스캔 지원

## 개발 실행

### Backend

```powershell
cd C:\Users\imagi\Documents\Playground\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

FastAPI는 `http://127.0.0.1:3000`에서 실행됩니다.

### Frontend

```powershell
cd C:\Users\imagi\Documents\Playground\frontend
npm install
npm run dev
```

개발용 Vite 서버는 `http://127.0.0.1:3001`에서 실행됩니다.

주의: 실제 앱 접속 주소는 백엔드가 서빙하는 `http://localhost:3000`입니다.

## API 개요

### `GET /scan?mock=true|false`

- Windows 버전 / 빌드
- Windows Update 상태
- Defender 활성화 여부
- RDP 활성화 여부
- 시작프로그램 목록
- 설치 프로그램 목록
- 실행 중 프로세스 수
- RAM 사용량
- 정리 후보 목록

### `GET /rules`

KISA 2019 Q2 룰셋 JSON을 그대로 반환합니다.

### `GET /recommend?mock=true|false`

스캔 결과와 룰셋을 비교해 아래 항목을 생성합니다.

- 보안 점수
- 성능 점수
- 위험도 요약
- 정리 가능 항목 수
- 룰별 추천 조치

### `POST /cleanup`

예시 요청:

```json
{
  "dry_run": true,
  "actions": [
    {
      "id": "startup::OEM Update Helper",
      "label": "자동 시작 비활성화: OEM Update Helper",
      "type": "startup_disable",
      "admin_required": false,
      "safe": true,
      "metadata": {
        "target": "C:\\Program Files\\OEM\\update-helper.exe"
      }
    }
  ]
}
```

기본 정책:

- `dry_run: true` 권장
- 시스템 필수 요소 관련 항목 자동 제외
- 실제 삭제보다 비활성화 위주
- 관리자 권한 필요 항목은 UI에서 표시

## Windows / 비Windows 동작

- Windows 환경: 실제 PowerShell/레지스트리/프로세스 기반 수집 시도
- 그 외 환경: `mock=true` 없이도 mock 데이터를 사용

## PyInstaller 빌드

```powershell
cd C:\Users\imagi\Documents\Playground\backend
pip install pyinstaller
pyinstaller --onefile --name kisa-cleaner --add-data "..\\rules\\kisa_2019_q2_rules.json;rules" run.py
```

## 참고

- 실제 실행 주소는 `http://localhost:3000`입니다.
- 프런트 정적 빌드 결과는 `frontend/dist`를 백엔드가 직접 서빙합니다.
