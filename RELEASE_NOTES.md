## ClipCatcher v2.0.16

### 수정 사항
- 결과 파일이 없거나 0바이트인 경우 다운로드 완료 대신 오류로 표시합니다.
- 병합 및 파일 저장이 끝나기 전에는 진행률을 최대 99%로 표시합니다.
- 다운로드 콘솔 및 오류 로그에서 서명 URL과 인증 정보를 가립니다.
- 기존 구간 진행률 및 CHZZK DASH 호환 처리, 설정과 저장 파일은 유지합니다.

### 검증
- Linux 클라우드 소스 회귀 테스트 139개, 하위 테스트 17개 통과.
- 생성된 로컬 영상의 실제 다운로드 및 2초 구간 다운로드, 결과 길이와 진행률 검증.
- Windows/macOS/Linux 배포 패키지는 자동 빌드와 smoke 검사 완료 후 공개합니다.
- 이번 수정은 모든 치지직/YouTube 영상에서 다운로드 성공을 보장하지 않습니다.

### 다운로드
- Windows x64: `ClipCatcher-Windows.zip`
- macOS Apple Silicon: `ClipCatcher-macOS.zip` (Intel 전용 빌드 없음)
- Linux x86_64: `ClipCatcher-Linux-x86_64.tar.gz` (glibc 2.35 이상, 명령줄 패키지)
- 무결성 확인: `SHA256SUMS`

Windows는 미서명, macOS는 ad-hoc 서명이며 Apple 공증은 포함하지 않습니다.
다운로드한 콘텐츠의 저작권과 플랫폼 이용약관을 준수해 주세요.
