## ClipCatcher v2.0.17

### 수정 사항
- 치지직 빠른 다시보기 HLS `.m4v`/MP4 형식 검사 충돌 진단 및 정상 다시보기 변환 후 재시도 안내.
- 공개·비암호화 HLS 재생목록, 공식 HTTPS 도메인 및 정상 fragmented MP4 조각 구조 검증 강화.
- 보호되거나 지원하지 않는 영상 거부. 기존 FFmpeg 보안 검사, 인증 및 정상 다시보기 변환 경로 유지.
- 기존 다운로드 완료 판정 및 진행률 유지, 진단 로그의 민감 정보 제거 유지.

### 검증
- macOS 소스 회귀 테스트 165개 통과. 합성 HLS 1.6초 구간 저장 결과와 영상·음성 스트림 확인.
- macOS Apple Silicon 시험 앱 코드 서명, GUI 및 CLI smoke 검사 통과.
- 실제 공개 빠른 다시보기의 480p 및 1080p60 8초 구간을 저장해 H.264/AAC와 디코딩 오류 없음을 확인했습니다.
- Windows/macOS/Linux 배포 패키지는 자동 빌드 및 smoke 검사 완료 후 공개합니다.
- 모든 영상·서비스·네트워크의 성공을 보장하지 않습니다.

### 다운로드
- Windows x64: `ClipCatcher-Windows.zip`
- macOS Apple Silicon: `ClipCatcher-macOS.zip` (Intel 전용 빌드 없음)
- Linux x86_64: `ClipCatcher-Linux-x86_64.tar.gz` (glibc 2.35 이상, 명령줄 패키지)
- 무결성 확인: `SHA256SUMS`

Windows는 미서명, macOS는 ad-hoc 서명이며 Apple 공증은 포함하지 않습니다.
다운로드한 콘텐츠의 저작권과 플랫폼 이용약관을 준수해 주세요.
