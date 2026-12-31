# 에이전트 인수인계 — Quick Field Keys (QGIS)

이 문서를 먼저 읽고, `README.md`(사용법·검증 범위), `PREUPLOAD_CHECKLIST.md`(업로드 전 점검),
`CHANGELOG.md`(버전 이력)를 이어서 본다. 개발에 필요한 것은 이 저장소 안에 모두 있다.

## 무엇인가

QGIS용 Python 플러그인. 레이어를 순회하며 속성을 프리셋·키보드로 편집하고, 프리셋별 대상
레이어·컬럼·값, 필드 잠금, SQL 필터, 객체 Undo, 원본 파일 즉시 저장을 제공한다. 순수 Python이며
별도 바이너리나 네트워크 의존성이 없다. Rust 소스는 이 배포에 포함되지 않는다.

## 현재 배포 상태 (2026-12-30 확인)

| 항목 | 값 |
|---|---|
| 저장소 버전 | 2.0.1 (`metadata.txt`), `release/2.0.1.json` 기록, **업로드 완료·승인 대기(in review)** (2026-12-31 제출) |
| 공식 페이지 | https://plugins.qgis.org/plugins/quick_field_keys/version/2.0.0/ — **Approved yes** (2.0.1은 2026-12-31 업로드·검토 중) |
| 공식 배포 ZIP | 2.0.0: 68,105바이트, SHA-256 `d2258322b8de1c13d71d2b3f8cbabd7c5eb6237786ec0b8b6aaee0d112dd3d1d` |
| 목록 페이지 최신 버전 | 승인 2.0.0 / 2.0.1 in review |
| 로컬 2.0.1 ZIP | `dist/quick_field_keys_2.0.1.zip` — 66,611바이트, SHA-256 `00dc4c050b50263beb131e634bec8621f8eaffbfbe8f2945a00ab431fe8930db` (`.gitignore` 대상, 공개 배포본 아님) |
| `metadata.txt` | `version=2.0.1`, `qgisMinimumVersion=3.44`, `qgisMaximumVersion=4.99`, `experimental=False` |
| 배포 시점 커밋 | 공개 2.0.0은 `e2a427743eda4d07ab53760b986fc9103f0af4b6`. 2.0.1 로컬 커밋은 `git log -1`로 확인한다. |
| GitHub 저장소 | https://github.com/HaYanJongSeong/qgis-quick-field-keys |

`build_release.py`는 기존 ZIP을 덮어쓰지 않으므로(`ZipFile(archive, 'x')`) 같은 버전을 다시
만들 수 없다. 새 ZIP은 버전을 올린 뒤 만든다.

**재빌드 ZIP은 공식 배포본과 바이트·해시가 다르다.** 엔트리 시각이 파일 수정 시각으로 들어가고,
줄바꿈은 체크아웃의 `core.autocrlf`를 따른다. 실측(2.0.0): `core.autocrlf=true` 클론은 Python
파일이 CRLF, `false` 클론은 LF로 빌드되며 둘 다 내용은 같다. 따라서 재빌드 검증은 ZIP 해시
비교가 아니라 **엔트리별 내용 비교**로 한다. 공식 ZIP의 `README.md`는 2.0.0 빌드 시점 판본이라
이후 저장소 변경과 다를 수 있다.

## 검증 기록의 한계

- `PREUPLOAD_CHECKLIST.md`의 상세 기록은 **1.7.9까지**이며 2.0.0·2.0.1 전용 점검표는 작성되지
  않았다. 2.0.0은 시험·빌드·업로드·승인만 확인했고, 포털의 보안/Qt6 스캔 출력은 저장소에 없다.
  2.0.1은 로컬 빌드·컨테이너 시험만 있고 업로드·승인 전이다.
- 그 문서의 `os._exit(0)` 서술은 당시 별도 래퍼에 대한 것이다. 현재 `tests/run_python_qgis.py`에는
  그 호출이 없으므로, 정상 종료(teardown) 검증 여부를 그 문장으로 주장하지 않는다.
- Linux 컨테이너의 QGIS 4.5.0-Master 프로세스는 6개 시험을 한 프로세스로 실행하거나
  `test_optimization.py`를 단독 실행한 뒤 teardown에서 exit 139(segfault)로 끝났다. 각 시험은
  모두 PASS를 출력했고, 같은 증상이 2.0.0 기준 HEAD 재실행에서도 재현됐다. 정상 종료를 확인한
  것으로 주장하지 않는다.

## 검증한 것

- 2.0.1: Debian trixie 컨테이너 `qgis-nightly`(QGIS 4.5.0-Master / Qt 6.8.2 / PyQt 6.9.0)의
  격리 환경(`QT_QPA_PLATFORM=offscreen`)에서 Python 시험 6개 스크립트 모두 PASS, QFK 네이티브
  로드 0회. 개별 실행 시 lifecycle·policies·qgis·navigation·bulk_reads는 exit 0이고
  `test_optimization.py`는 PASS 뒤 teardown exit 139.
- 2.0.1 시험 범위: 프리셋별 대상 레이어 적용, 다른 레이어 선택 무변화, 활성 레이어 선택 시 경고
  중단, `(지정 레이어)` 기본값, layer 없는 구버전 JSON 하위호환, 대화상자 레이어 변경 시 컬럼
  갱신·대상 레이어 기준 검증, 기존 회귀·정책·위젯·반복 로드/언로드, 임시 GeoPackage 저장·재열기.
- 2.0.0 기준: Windows QGIS 4.2.3 / Qt 6.11의 격리 프로세스에서 회귀·정책·위젯·반복
  로드/언로드와 임시 GeoPackage 저장·재열기 시험 통과.
- `metadata.txt` 필수 항목, 공개 URL, GPL-3.0 전문, ZIP 내 파일 목록·바이트 일치·무결성 검사
  (`build_release.py` 내부 검사). 로컬 2.0.1 ZIP은 21개 엔트리와 `version=2.0.1` 확인.
- 공식 배포 ZIP 2.0.0을 내려받아 SHA-256과 `metadata.txt`의 `version=2.0.0`, `experimental=False`
  확인.

## 검증하지 않은 것 — 통과했다고 쓰지 말 것

- **사용자 직접 사용 테스트 없음.** 작성자가 손으로 시험한 기록이 아니다.
- 2.0.1의 Windows QGIS 4.2.3 / Qt 6.11 재시험 없음(4.2.3 기록은 2.0.0 기준).
- QGIS 3.44(Linux/Qt5 계열), macOS, Linux 데스크톱 GUI(Linux는 컨테이너 offscreen 헤드리스만 확인).
- 물리 키보드 단축키 실사용, Plugin Manager를 통한 설치 경로.
- 대용량 레이어나 실제 업무 데이터에서의 성능.
- 2.0.1의 plugins.qgis.org 업로드 후 승인(제출만 완료, 승인 전).

## 이어서 개발하는 방법

QGIS가 설치된 환경에서, QGIS 실행 중이 아니라 별도 프로세스 Python으로 실행한다:

```text
python tests/run_python_qgis.py test_python_ui_lifecycle.py test_python_policies.py test_qgis.py test_navigation.py test_optimization.py test_bulk_reads.py
python build_release.py /path/to/output
```

시험은 프로필·프로젝트·픽스처를 격리하며, import 전에 이 플러그인의 네이티브 로드를 차단한다.
`test_navigation.py`가 가장 큰 비중을 차지하므로 탐색·프리셋·Undo를 건드리면 반드시 돌린다.

## 사용자 요구사항 (재협상 대상 아님)

- 패널 순서는 레이어 → 정렬·필터·선택 범위 → 탐색 → 줌 → 편집 → 속성이다.
- 프리셋별 Apply 버튼을 두지 않는다. 숫자 단축키와 명령으로 적용한다.
- 필터 적용은 `↻` 한 버튼이다. 긴 `Apply filter / reload` 문구로 되돌리지 않는다.
- 표시 컬럼은 눈 아이콘 선택창으로 고른다. 숨긴 컬럼의 값·프리셋·잠금은 그대로 보존한다.
- Save는 확인창 없이 지정 레이어의 **원본 파일에 즉시** 쓴다. 프로젝트 저장이 아니고,
  프로젝트 저장이나 가짜 Undo로 대체하지 않는다. 자동 저장을 강조하지 않는다.
- 컬럼 오른쪽 잠금 아이콘이 원래 요구사항이다. SDK가 지원하지 않아 별도 잠금 체크박스를
  임시 대안으로 두었고, 동등하다고 주장하지 않는다.
- 조건 입력 간이창(필드/연산자/값)은 **사용자가 거절**했다. QGIS식 표현식 편집기(편집칸,
  필드·값 목록, 함수 목록, 도움말, 검증)가 목표이며, 지원 전까지는 직접 SQL과 `↻`를 유지한다.
  간이창을 다른 형태로 다시 넣지 않는다.
- 레이어를 고르면 자동으로 준비된다. Hold/Capture 단계를 요구하지 않고, 활성 레이어와 편집
  대상을 분리한다.
- Alt+1~9 프리셋은 프리셋별 대상 레이어·컬럼·값을 가진다. 레이어 콤보 첫 항목 `(지정 레이어)`는
  탐색 패널의 지정 레이어를 쓰고, 그 외에는 프로젝트 벡터 레이어를 이름으로 표시한다. `layer`
  항목이 없는 구버전 프리셋은 지정 레이어를 사용한다.
- 프리셋 적용은 대상 레이어의 `selectedFeatureIds()`만 사용한다. 대상 레이어에 선택이 없거나
  대상 레이어가 없거나 무효하면 경고 후 중단한다. 다른 레이어의 값은 바꾸지 않는다. 활성
  레이어가 대상 레이어와 다르고 활성 레이어에 선택 피처가 있으면 경고하고 중단한다(사용자가
  보이는 활성 레이어에 적용된다고 오해한 채 다른 레이어를 조용히 수정하지 않기 위함).

## 실행·검증 환경

- Miriam 컨테이너 검증: `qgis-nightly`(Debian trixie, QGIS 4.5.0-Master, Qt 6.8.2, Python
  `/usr/bin/python3`, QGIS Python 모듈 `/usr/share/qgis/python`). 저장소를 `podman cp`로 복사한
  뒤 `PYTHONPATH=/usr/share/qgis/python QT_QPA_PLATFORM=offscreen /usr/bin/python3 tests/run_python_qgis.py ...`
  로 실행한다. 전체 시험은 PASS를 출력하지만 위에 적은 teardown exit 139가 기준 HEAD에서도
  재현된다.
- 검증에 쓴 Windows 환경(2.0.0 기준): `C:\Program Files\QGIS 4.2.3\bin\python-qgis.bat`.
  설치 경로는 환경마다 다르므로 실제 경로를 확인해 쓴다. QGIS가 실행 중인 콘솔이 아니라
  별도 프로세스로 돌린다.
- 시험은 `QT_QPA_PLATFORM=offscreen`과 임시 `QGIS_CUSTOM_CONFIG_PATH`로 격리되며, import 전에
  네이티브 로드를 차단한다. QGIS가 설치되지 않은 환경에서는 이 시험을 돌릴 수 없다.
- GUI 실사용 검증(마우스·물리 키보드)은 자동화하지 않았다. 정지 화면 캡처만으로 조작 성공을
  주장하지 않는다.

## 사람이 해야 하는 단계

- plugins.qgis.org 업로드와 승인은 유지보수자 계정 작업이다. 에이전트가 대신 제출하거나
  승인 상태를 추정하지 않는다. 업로드 후 `Approved yes`를 실제 페이지에서 확인한다.
- 새 버전 공개 전 사용자 직접 시험 여부는 사용자가 결정한다. 대신 결정하지 않는다.

## 공개본 검증

`release/2.0.0.json`에 공개 ZIP의 SHA-256과 엔트리 30개의 해시(원본 바이트와 LF 정규화)를 기록했다.
ZIP 바이트는 재현되지 않으므로 이 기록이 "우리가 올린 그 파일인가"의 기준이다. 2.0.1 공개 기록은 `release/2.0.1.json`에 작성했다(업로드 ZIP과 동일).

```text
python tools/verify_release.py release/2.0.0.json quick_field_keys_2.0.0.zip
```

재빌드 대조는 **릴리스 커밋에서** 한다. 현재 `main`은 릴리스 이후 문서가 바뀌어 내용이 다르다.

이때 `tools/`와 `release/`는 2.0.0 태그 이후에 추가됐으므로 작업 트리로 복사해야 한다.

```text
git fetch --tags
git worktree add --detach /tmp/rel v2.0.0
cp -r tools release /tmp/rel/
python -B /tmp/rel/tools/verify_release.py /tmp/rel/release/2.0.0.json --build
```

`--build`는 ZIP 해시·크기 차이를 `note:`로만 표시하고, 엔트리 내용이 다르면 실패한다.

## 릴리스 순서

1. `quick_field_keys/metadata.txt`의 `version`을 올리고 `CHANGELOG.md`에 항목을 추가한다.
2. 시험을 모두 통과시킨다.
3. `python build_release.py <출력폴더>`로 ZIP을 만들고 SHA-256을 기록한다.
4. `main`에 커밋·푸시한다.
5. plugins.qgis.org에 ZIP을 업로드하고 승인 결과를 확인한다. 업로드·승인은 계정 작업이며,
   업로드가 곧 승인은 아니다.
6. 저장소 README의 검증 범위 표기를 실제 검증한 범위로 갱신한다.

## 변경 시 지킬 것

- 공개된 버전의 ZIP 바이트를 바꾸지 않는다. 수정은 새 버전으로 낸다.
- `build_release.py`의 포함 목록에 없는 파일(생성물·`__pycache__`·Rust 소스)은 패키지에 넣지 않는다.
  스크립트가 검사하므로 목록을 늘릴 때는 이유를 커밋 메시지에 남긴다.
- 저장은 프로젝트 저장이 아니라 **원본 파일 즉시 쓰기**다. 대상 레이어·출처 확인과 실패 처리
  순서를 유지하고, 확인창을 추가하지 않는다(사용자 요구: Save는 즉시 반영).
- 필터 적용은 `↻` 버튼으로 유지한다. 긴 `Apply filter / reload` 문구로 되돌리지 않는다.
- 조건 입력 간이창은 사용자가 거절했다. QGIS식 표현식 편집기로 대체하지 않는 한 다시 넣지 않는다.
- 미지원·미검증 항목은 README에 그대로 남긴다. QGIS 3.44 지원을 주장하려면 실제 시험이 필요하다.
- 프리셋은 `{'layer','field','value','null'}` 형식을 유지한다(`layer`는 레이어 id, 지정 레이어는
  `''`). `apply`는 대상 레이어의 `selectedFeatureIds()`만 사용하고, 활성 레이어가 대상과 다르며
  활성 레이어에 선택 피처가 있으면 경고 후 중단하는 안전장치를 유지한다. 다른 레이어의 값이
  바뀌면 안 된다.

## 자동 검사(CI)

워크플로 파일은 GitHub 토큰에 `workflow` 스코프가 있어야 푸시된다. 현재 토큰에는 없으므로 CI를
쓰지 않고, 위 명령들을 손으로 돌린다. CI를 켜려면 `gh auth refresh -s workflow`로 스코프를
추가한 뒤 `.github/workflows/`에 같은 단계를 넣는다. 호스트 시험(RustGIS 설치·QGIS)은 CI에서
돌릴 수 없으므로 어차피 수동 게이트다.
