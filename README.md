# ClipCatcher

치지직 VOD와 클립을 다운로드할 수 있는 데스크톱 애플리케이션입니다.

ClipCatcher는 기존 `chzzkdownloader`를 발전시킨 후속작으로, 더 나은 UI, 더 안정적인 다운로드 경험, 그리고 확장 가능한 구조를 목표로 만들었습니다.
이 계정에서는 ClipCatcher를 대표 프로젝트로 운영합니다.

## Why ClipCatcher

- 치지직 VOD와 클립을 더 편하게 다운로드
- GUI 기반으로 누구나 쉽게 사용 가능
- Windows / macOS에서 바로 실행 가능한 배포본 제공
- 이후 채팅/분석 도구와 연결 가능한 메인 앱

## Main Features

- 치지직 VOD 다운로드
- 치지직 클립 다운로드
- 해상도 선택 및 다운로드 품질 제어
- 여러 영상 링크를 한 줄씩 붙여넣어 기본 순차 대기열에 추가
- 순차 다운로드 큐와 진행중/완료/실패 상태 관리
- 완료 파일 및 다운로드 저장 폴더 바로 열기
- YouTube 다운로드의 Final Cut Pro 호환 코덱 우선 선택
- 치지직 빠른 다시보기의 실제 HLS 길이 기반 시간 범위 검증
- 직관적인 GUI 제공
- 크로스 플랫폼 배포 지원

## Latest Update

v2.0.17에서는 치지직 빠른 다시보기 HLS의 fMP4 형식 호환 문제를 진단하고, 기존 빠른 다시보기 처리 경로에 공개·비암호화 여부와 정상 미디어 형식 검사를 강화했습니다. v2.0.16의 다운로드 완료 판정·진행률·진단 로그 개선 및 기존 DASH 호환성 처리를 유지합니다. 공개된 패키지는 [최신 릴리스](https://github.com/ThankyouJerry/ClipCatcher/releases/latest)에서 확인하세요.

- FFmpeg의 `.m4v` 조각과 MP4 형식 검사 불일치 오류를 구별하고, 정상 다시보기 변환 후 재시도하도록 안내합니다. 보안 검사와 접근 권한은 변경하지 않습니다.
- 공개·비암호화 HLS만 빠른 다시보기로 처리하고, 신뢰된 HTTPS 주소·MP4 조각 구조를 확인하며 지원하지 않는 형식과 보호된 영상은 거부합니다.
- macOS Apple Silicon에서 공개 빠른 다시보기의 480p와 1080p60 8초 구간 저장, 영상·음성 스트림 및 디코딩을 검증했습니다. 모든 영상의 성공을 보장하지 않습니다.
- 최종 파일 저장 전에는 진행률을 최대 99%로 표시하고, 결과 파일이 없거나 비어 있으면 실패로 처리합니다.
- 다운로드 로그의 민감한 URL 및 인증 정보 노출을 줄였습니다.
- 구간 다운로드가 진행 중인데도 0%로 남던 진행률 표시를 개선했습니다.
- 일부 단일 파일 DASH 목록에서 `KeyError('sourceURL')`가 발생하던 문제를 수정했습니다.
- 오래된 외부 yt-dlp보다 최신 번들을 사용하고, CHZZK VOD에는 호환 처리가 포함된 엔진을 사용합니다.
- 실패 항목의 `오류 상세`에서 전체 메시지를 확인·복사할 수 있습니다. 민감정보를 제거한 로컬 진단 로그도 저장합니다.
- CHZZK API의 HTTP 상태, 프록시, 인증서, 연결, 시간초과 오류를 구별합니다.
- 기존 설정·쿠키·저장 폴더와 다운로드 자료를 유지합니다.

Windows x64 GUI, macOS Apple Silicon GUI, Linux x86_64 CLI 패키지와 `SHA256SUMS`를 릴리스 페이지에서 받을 수 있습니다. 기존 다운로드 파일은 유지됩니다. 플랫폼별 실행 방법과 서명 제한은 아래 Download 항목을 확인하세요.

`v2.0.10`에서는 변경된 치지직 클립 API에 맞춰 클립 정보·화질 조회와 다운로드를 복구했습니다. 다운로드 시작 직전에 NAVER 재생 API에서 만료되지 않은 클립 주소를 다시 받아 대기열에서도 안정적으로 처리합니다. 치지직 VOD/클립과 YouTube 링크를 실제 호스트 기준으로 검증하고, 메타데이터 요청에 시간 제한·재시도·응답 크기 제한을 적용했습니다. 앱에서 설치하는 `yt-dlp`는 공식 SHA-256 체크섬과 실행 가능 여부를 확인한 뒤에만 기존 파일을 교체합니다.

다운로드 안정성도 함께 강화했습니다. YouTube 재생목록 링크는 선택한 영상 한 개만 처리하며, 취소할 때 `yt-dlp`와 수동 HLS 병합에 사용되는 FFmpeg 프로세스까지 함께 종료합니다. 빠른 다시보기용 HLS 쿠키는 NAVER 도메인에만 전송하고, 재생목록/세그먼트 다운로드에는 제한 시간·재시도·크기 제한을 적용합니다. 앱 전용 `yt-dlp` 설치·업데이트는 백그라운드에서 진행되어 설치 중에도 화면이 멈추지 않습니다.

버전별 변경 내용은 [CHANGELOG.md](CHANGELOG.md)에서 확인할 수 있습니다.

## 사용 방식

- v2.0.12: 상단 메뉴바의 `도움말 → yt-dlp 상태 확인`에서 사용 가능 여부·버전·경로를 확인하고 `다시 확인`으로 재검사할 수 있습니다. 설치 파일을 변경하지 않으며, 최신 버전 조회는 아닙니다. 업데이트는 별도의 `yt-dlp 설치/업데이트` 메뉴를 사용합니다.

- `단일 파일`: 링크 하나의 정보를 가져온 뒤 화질과 시작·종료 시간을 선택해 다운로드합니다.
- `여러 파일`: 링크를 한 줄에 하나씩 입력하고 `대기열에 추가`를 누릅니다. 각 영상은 전체 길이와 확인 가능한 최고 화질로 추가되며, 기본 설정에서는 한 개씩 순서대로 다운로드합니다. 추가 중에는 버튼을 다시 눌러 남은 링크 조회를 중단할 수 있습니다.

## Screenshots

v2.0.13 소스의 실제 Qt 화면입니다. 화면 설명을 위한 샘플 제목·상태·진행률을 사용했으며, 실제 영상 조회나 다운로드 성공을 증명하는 화면은 아닙니다. 운영체제에 따라 글꼴과 창 장식은 다를 수 있습니다.

![ClipCatcher v2.0.13 청록색 테마와 단일 영상·시간 범위 선택 샘플](assets/screenshots/v2.0.13-main.png)

### 여러 파일 입력

![ClipCatcher v2.0.13 여러 파일 입력 샘플](assets/screenshots/v2.0.13-batch.png)

| 저장 완료 안내 (샘플) | 실패 안내 (샘플) |
| --- | --- |
| ![ClipCatcher v2.0.13 완료 탭 샘플](assets/screenshots/v2.0.13-completed.png) | ![ClipCatcher v2.0.13 실패 탭 샘플](assets/screenshots/v2.0.13-failed.png) |

## Project Position

ClipCatcher는 이 계정의 대표 프로젝트입니다.

관련 보조 도구:
- [chzzk-chat-exporter](https://github.com/ThankyouJerry/chzzk-chat-exporter): 치지직 채팅을 CSV로 내보내는 크롬 확장 프로그램
- [streamstamp](https://github.com/ThankyouJerry/streamstamp): 유튜브 타임스탬프 관리 도구

## Download

최신 실행 파일은 [최신 릴리스](https://github.com/ThankyouJerry/ClipCatcher/releases/latest) 페이지에서 받을 수 있습니다.

- Windows x64 GUI: `ClipCatcher-Windows.zip`
- macOS Apple Silicon GUI: `ClipCatcher-macOS.zip` (Intel Mac 전용 빌드 없음)
- Linux x86_64 CLI: `ClipCatcher-Linux-x86_64.tar.gz` (glibc 2.35 이상, GUI 없음)
- 무결성 확인: `SHA256SUMS`

Windows 앱은 코드 서명되지 않았고 macOS 앱은 ad-hoc 서명만 사용합니다(Apple 공증 없음).
Linux 실행 방법은 [패키지 안내](docs/LINUX_PACKAGE.md)를 참고하세요. 서비스별 접속 제한과 실제 다운로드 가능 여부는 별도 확인이 필요합니다.

## Website

ClipCatcher 소개, 사용사례, 사용법은 GitHub Pages에서 볼 수 있습니다.

- [ClipCatcher Website](https://thankyoujerry.github.io/ClipCatcher/)

## Runtime Dependency

실행/병합 과정에서 아래 도구가 필요합니다.

- `ffmpeg`
- `ffprobe` (선택 사항, 검증용; 배포 패키지에 포함하지 않음)
- `yt-dlp` (소스 실행 기준)

이미 실행 가능한 `yt-dlp`가 앱 전용 폴더, 시스템 경로 또는 Python 패키지에 있다면 다시 설치하지 않아도 됩니다. 비트레이트 정보가 없으면 `kbps` 수치만 생략합니다. `자동 선택 (다운로드 시 화질 결정)`은 해상도 목록을 확보하지 못해 다운로드 시 사용 가능한 포맷을 고른다는 뜻입니다. YouTube는 Final Cut 호환 H.264 화질을 표시하며, 2:1·세로 영상 등은 `960p (1920×960)`처럼 실제 크기를 표시합니다.

## Run From Source

```bash
git clone https://github.com/ThankyouJerry/ClipCatcher.git
cd ClipCatcher
pip install -r requirements.txt
python src/main.py
```

## Recommended For

- 치지직 다시보기를 자주 저장하는 사용자
- 클립과 VOD를 한 앱에서 관리하고 싶은 사용자
- GUI 기반 다운로드 도구를 선호하는 사용자

## Copyright Notice

ClipCatcher는 사용자가 접근 가능한 영상의 저장을 돕는 도구입니다.
프로그램 사용과 다운로드는 자유롭게 할 수 있지만, 영상과 음성 등 콘텐츠의 저작권은 원 저작권자에게 있습니다.
개인 보관 범위를 넘어 재업로드, 공유, 편집물 공개, 상업적 이용을 할 때는 각 플랫폼의 이용약관과 원 저작권자의 허락 범위를 반드시 확인해주세요.

## Roadmap

- 다운로드 안정성 개선
- UI/UX 개선
- 채팅/분석 도구와의 워크플로우 연결 강화

## License

MIT License

## Cross-platform CLI / Linux Cloud

Windows·macOS·Linux에서 같은 다운로드 코어를 사용합니다. GUI에도 동일한 파일명 처리·최종 파일 경로 추적·POSIX 프로세스 정리 개선이 적용됩니다. CLI는 디스플레이나 PyQt6 없이 치지직 공개 VOD/클립과 YouTube 영상을 처리합니다.
Linux x86_64 실행 파일은 [v2.0.13 릴리스](https://github.com/ThankyouJerry/ClipCatcher/releases/tag/v2.0.13)에서 받을 수 있습니다. 아래는 소스 실행 방법으로, Python 3.10 이상과 시스템 FFmpeg가 필요합니다. FFprobe는 추가 검증용 선택 도구입니다. 번들 패키지 실행 방법은 [Linux 패키지 안내](docs/LINUX_PACKAGE.md)를 참고하세요.

```bash
# Ubuntu / Debian (관리자 권한이 있는 환경)
sudo apt-get update && sudo apt-get install -y python3-venv ffmpeg
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-headless.txt
python src/main.py --cli check
python src/main.py --cli info 'https://chzzk.naver.com/video/14046440'
# 명시적으로 구간을 지정하면 전체 VOD 다운로드를 피할 수 있습니다.
python src/main.py --cli download 'https://chzzk.naver.com/video/14046440' \
  --start 00:01:00 --end 00:01:10 --quality 720p --output-dir ./downloads
```

- `python src/cli.py ...`로도 같은 명령을 사용할 수 있습니다.
- `check`: 로컬 yt-dlp/FFmpeg 상태를 JSON으로 출력합니다. 설치/업데이트나 영상 서비스 요청을 하지 않습니다.
- `info`: 공개 메타데이터를 조회하고 제목, 길이, 화질을 JSON으로 출력합니다. 미디어를 저장하지 않습니다.
- `download`: 영상 하나를 저장합니다. 시간 옵션을 생략하면 전체 영상을 다운로드합니다. `--start`만 지정하면 끝까지 다운로드합니다.
- 시간은 초, `MM:SS`, `HH:MM:SS` 형식이며 소수 초도 지원합니다. 종료 시각은 시작 시각보다 커야 합니다.
- `--quality 720p`는 최대 높이입니다. 해당 높이 이하의 확인 가능한 화질이 없으면 오류로 종료합니다. 생략하면 확인된 최고 화질을 선택합니다. YouTube는 기존 앱과 같은 H.264/AAC 호환 형식을 사용합니다.
- 기본 저장 위치는 실행한 디렉터리의 `downloads/`입니다. `--output-dir`로 쓰기 가능한 절대/상대 경로를 선택하세요. 파일명에 고유 접미사를 붙여 같은 영상의 반복 작업을 구분합니다.
- 성공 시 표준 출력은 최종 파일 경로, 진행/진단 메시지는 표준 오류입니다. 종료 코드는 성공 `0`, 실행 실패 `1`, 잘못된 인수 `2`, 중단 `130`입니다. Ctrl+C와 SIGTERM은 다운로드 및 자식 프로세스 정리를 요청합니다.
- CHZZK API/HLS 요청은 기존 운영 환경의 HTTPS 프록시와 `NO_PROXY` 설정을 따릅니다. 프록시를 새로 구성하지 않으며 `.netrc` 인증을 자동으로 읽지 않습니다. HTTPS 검증, 리디렉션 차단 및 CDN 쿠키 제한은 유지합니다.
- CLI는 GUI의 저장된 설정/쿠키를 읽지 않습니다. 로그인, 성인 인증, 회원 전용 콘텐츠는 지원 범위 밖입니다. 서비스 차단/네트워크 제한/접근 권한 문제를 우회하지 않습니다.
- 일반 VOD·클립·YouTube는 기존 yt-dlp 경로, 변환 전 CHZZK VOD는 기존 수동 HLS 다운로드 경로를 공유합니다. 원본의 키프레임/서버/형식에 따라 구간 요청에도 추가 미디어 전송 및 재인코딩이 필요할 수 있습니다.
- GUI는 기존 `requirements.txt` 설치와 `python src/main.py` 실행 방식을 유지합니다. Linux 앱 전용 도구 폴더는 절대 경로인 `$XDG_DATA_HOME/ClipCatcher/bin`, 미설정 시 `~/.local/share/ClipCatcher/bin`입니다.

### 테스트

```bash
# Qt 없는 환경에서 실행 가능한 오프라인 테스트
python -m pip install pytest
python -m pytest -q tests/test_cli.py tests/test_headless_regressions.py tests/test_headless_integration.py \
  tests/test_url_utils.py tests/test_segment_downloader.py \
  tests/test_app_tools.py tests/test_dependency_check.py

# GUI 의존성이 설치된 개발 환경: 기존 UI 회귀 테스트도 포함
QT_QPA_PLATFORM=offscreen python -m pytest -q
```

테스트는 실제 외부 영상 다운로드 성공을 보증하지 않습니다. 사이트별 접근과 포맷은 변경될 수 있습니다.

### Windows / macOS CLI

macOS는 `brew install ffmpeg`, Windows는 FFmpeg/FFprobe를 설치하고 PATH에 등록한 뒤 가상 환경을 만드세요. Windows PowerShell에서는 다음처럼 활성화 없이 실행할 수 있습니다.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-headless.txt
.\.venv\Scripts\python.exe src/main.py --cli check
.\.venv\Scripts\python.exe src/main.py --cli info 'https://chzzk.naver.com/video/14046440'
```

macOS/Linux는 위 POSIX 명령을 사용합니다. 가상 환경을 활성화하지 않아도 CLI는 필요 시 현재 Python의 `-m yt_dlp`를 별도 프로세스로 실행하여 중단 처리를 유지합니다. GUI 실행 방식과 기존 설정 위치는 변경하지 않습니다.

### 검증 범위

- Linux Python 3.12: 전체 회귀 테스트, Qt 미설치 환경의 CLI 테스트, `check`/`--smoke` 실행을 확인했습니다.
- 실제 FFmpeg로 만든 1초짜리 로컬 테스트 영상을 yt-dlp로 저장하고 FFprobe로 길이와 최종 경로를 검증합니다. 외부 VOD 다운로드 검증과는 별개입니다.
- `6d81aba`의 [첫 크로스플랫폼 CI 실행](https://github.com/ThankyouJerry/ClipCatcher/actions/runs/39124900070)에서 9개 작업이 모두 통과했습니다. 후속 변경은 해당 커밋의 Actions 결과를 확인하세요.
- Windows·macOS·Linux의 Python 3.10/3.12 headless 테스트와 세 운영체제의 GUI 회귀 테스트를 GitHub Actions 매트릭스로 구성했습니다. 각 실행의 성공 여부는 [Actions](https://github.com/ThankyouJerry/ClipCatcher/actions/workflows/headless-tests.yml)에서 확인하세요. CI 구성 자체가 실행 성공을 의미하지는 않습니다.
- 개발 Linux 클라우드의 초기 직접 연결은 DNS 이름 해석에 실패했습니다. 후속 로컬 수정에서 기존 HTTPS 프록시 설정을 적용한 공개 CHZZK API 조회가 성공했습니다. 외부 영상과 설치 파일의 검증 결과는 아래 후속 검증 기록을 확인하세요. 이 기록은 초기 검증 당시의 상태입니다. 현재 공개 패키지는 위 릴리스 링크를 참고하세요. 이 기록만으로 실제 YouTube 다운로드 성공을 주장하지 않습니다.
- 실제 macOS에서 `6d81aba`의 `check`·`--smoke`와 전체 94개 테스트(+11 subtests)가 통과했습니다. 공개 CHZZK VOD `15733051`의 `04:38:15–04:38:25` 구간만 쿠키 없이 내려받아 10.000초, H.264 852×480, AAC 48 kHz 스테레오, 2,031,000바이트를 확인했습니다. 전체 파일 디코딩 오류 없음, 프레임 확인 및 ffplay 재생/자동 종료도 검증했습니다. 전체 VOD를 다운로드한 검증은 아닙니다.
- 후속 프로세스 정리 수정 `29b0fcd`는 같은 Mac에서 취소·프로세스·스레드 관련 14개 테스트를 다시 통과했습니다. 해당 커밋에서 전체 테스트 또는 외부 미디어 다운로드를 Mac에서 반복 실행했다는 의미는 아닙니다.
- 후속 로컬 수정 `9d63de9`에서는 Linux 클라우드에서 기존 HTTPS 프록시 설정을 적용한 실제 CLI 다운로드가 성공했습니다. 공개 CHZZK VOD `15733051`의 `04:38:15–04:38:25`, 최대 480p를 기존 수동 HLS 경로로 처리해 겹치는 7개 세그먼트만 내려받았습니다. 시스템 FFmpeg 7.1.5로 10.000초 H.264 852×480 + AAC 파일(2,031,644바이트)을 생성했으며 전체 파일 디코딩 검사가 통과했습니다. 별도의 직접 yt-dlp 실험에서 발생한 원격 HLS 오류는 이 앱 경로의 결과와 구분합니다.
- 같은 후속 로컬 소스에서 전체 110개 테스트(+11 subtests), Qt 미설치 환경의 66개 테스트(+11 subtests)가 통과했습니다. 재빌드한 Linux x86_64 CLI 실행 파일도 의존성 확인, 번들 yt-dlp의 로컬 HTTP 영상 다운로드, 번들 FFmpeg의 1초 AVI 변환을 통과했습니다. 이는 해당 수정 당시의 검증 기록입니다. 이후 v2.0.13의 Windows/macOS/Linux 네이티브 패키지 빌드와 smoke 검사가 통과했으며 세 패키지가 공개되었습니다. 패키지 검사는 모든 외부 영상·네트워크에서의 다운로드 성공을 보증하지 않습니다.

### v2.0.13 문서·화면 기준

청록색 UI와 설정 복구를 함께 적용한 회귀 테스트 120개(+17 subtests)가 통과했습니다. Windows/macOS GUI 및 Linux CLI 패키지를 제공합니다. 위 스크린샷은 릴리스 소스 `43f6006`을 사용한 오프라인 샘플 화면이며, 기존 실제 CHZZK 구간 다운로드 검증과 구분합니다. 상세 변경 사항은 [CHANGELOG.md](CHANGELOG.md), 플랫폼별 주의 사항은 [RELEASE_NOTES.md](RELEASE_NOTES.md)를 참고하세요.
