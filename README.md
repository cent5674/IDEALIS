# IDEALIS 1.2.0

**Idealized Dynamics, Electromagnetism, And Light with Interactive Simulation**

역학, 전자기학 및 광학의 이상화된 물리 실험 시뮬레이터.

## 소스 구조

- `index.html`: 1.2.0의 데스크톱용 시뮬레이터 소스 (HTML/CSS/JS, 내장 예제 제거)
- `main.js`: Electron 메인 프로세스, 운영체제 파일 메뉴 및 외부 예제 폴더 검색
- `preload.js`: 제한된 네이티브 파일 메뉴/열기 연결
- `package.json`: Electron 의존성, 버전 및 빌드 설정
- `Examples/`: 외부 배포용 JSON 예제 56개 (앱 내부에 넣지 않음)
- `IQL-1.0.ebnf`: 고급분석 언어 명세
- `scripts/`: 독립 HTML을 데스크톱용으로 변환하고 배포 ZIP을 만드는 스크립트

## 준비

Node.js 22 이상, npm, Python 3을 설치합니다. Mac에서는 Homebrew를 사용할 수 있습니다.

```sh
brew install node python
npm ci
npm start
```

`npm start`는 개발 중인 앱을 실행합니다. 예제는 파일 → 실험 불러오기로 열 수 있습니다.

## HTML을 수정한 뒤

데스크톱용 `index.html`을 직접 수정했다면 HTML 외 파일을 변경할 필요 없이 빌드하면 됩니다.

기존 독립형 브라우저 HTML(`mechanics_simulator-5.html`)을 새로 받았다면 네이티브 메뉴 연동과 예제 제거를 자동 적용하는 다음 스크립트를 사용합니다.

```sh
python3 scripts/import_html.py "/경로/mechanics_simulator-5.html"
npm start
```

HTML의 주요 연동 지점이 변경되면 스크립트는 오류를 표시하고 기존 index.html을 보존합니다. 이 경우 스크립트의 연동 규칙을 수정해야 합니다. 예제 JSON의 추가/수정은 Examples 폴더에서 별도로 관리합니다. 버전을 높일 때는 package.json의 version도 갱신합니다(예: `npm version 1.2.1 --no-git-tag-version`).

## 빌드

Mac에서 Apple Silicon 및 Intel 앱을 빌드합니다:

```sh
npm run build:mac
```

Windows x64 무설치(Portable) 프로그램을 빌드합니다:

```sh
npm run build:win
```

Windows에서 Python 명령이 `py`인 경우 `npm ci` 후 `py -3 scripts/build.py win`을 사용합니다. Windows 빌드는 Electron 디렉터리 빌드(설치 프로그램 없음)입니다. Windows 또는 Mac에서 생성할 수 있으며, 실제 실행은 Windows x64 환경에서 확인하세요. macOS 빌드는 Mac에서 실행합니다.

배포 ZIP은 `dist/release/`에 저장됩니다. Windows ZIP에는 IDEALIS 폴더(IDEALIS.exe, DLL, resources 및 외부 Examples)가 포함됩니다. 압축을 전부 해제한 뒤 IDEALIS.exe를 실행하세요. EXE만 다른 곳으로 옮기면 실행되지 않습니다. Mac ZIP에는 macOS APP과 외부 Examples 폴더가 나란히 포함됩니다. 빌드 중에는 `dist/raw/`에 중간 산출물이 생성됩니다.

이 프로젝트에 포함된 빌드 설정은 기존 재패키징 빌드를 대체하는 표준 electron-builder 설정입니다. 실제 실행/서명/공증 동작은 대상 OS에서 별도로 검증해야 합니다. Mac 빌드는 ad-hoc 서명을 시도하며 Apple Developer ID 서명이나 공증을 수행하지 않습니다. Windows 빌드도 별도 서명 인증서가 설정되어 있지 않습니다. 첫 배포 전에 두 운영체제에서 실행 테스트를 권장합니다.

## GitHub

이 소스 디렉터리의 내용을 레포지토리 최상위에 넣고 커밋하면 됩니다. node_modules 및 dist는 .gitignore로 제외됩니다. 배포 ZIP은 Releases에 첨부합니다. GPL-3.0 조건으로 배포할 경우 해당 버전의 소스 및 빌드 스크립트도 제공해야 합니다.

## License

IDEALIS: GNU General Public License v3.0 (GPL-3.0-only). See LICENSE.
Embedded fonts are separately licensed under the SIL Open Font License. See THIRD_PARTY_NOTICES.txt and the original HTML notices. Electron and Chromium retain their respective licenses and notices.
