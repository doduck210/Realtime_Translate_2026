# RTMP 테스트 스트림 구성 가이드 (TestInput 폴더 사용)

이 문서는 `TestInput` 폴더에 정리된 환경에서 `rtmp_stt.py` 테스트를 위해 로컬 RTMP 서버를 구동하고 영상을 무한 루프로 송출하는 방법을 설명합니다.

## 1. MediaMTX (RTMP 서버) 실행

MediaMTX는 RTMP, HLS 등 다양한 프로토콜을 지원하는 경량 미디어 서버입니다.

### 실행 방법
터미널에서 `TestInput` 디렉토리로 이동 후 실행합니다.
```bash
cd TestInput
./mediamtx
```
*   **기본 RTMP 포트:** 1935
*   **기본 HLS 포트:** 8888 (브라우저 확인용)

---

## 2. 테스트 영상 송출 (FFmpeg)

`TestInput/TrumpSpeech.mp4` 파일을 RTMP 서버의 `live/trump` 경로로 무한 반복 송출합니다.

### 송출 명령어 (프로젝트 루트에서 실행 시)
새 터미널을 열고 아래 명령어를 입력하세요.
```bash
ffmpeg -re -stream_loop -1 -i TestInput/TrumpSpeech.mp4 \
  -c:v libx264 -preset ultrafast -tune zerolatency \
  -c:a aac -f flv rtmp://localhost/live/trump
```

### 옵션 상세 설명
*   `-re`: 실제 재생 속도(Real-time)에 맞춰 송출
*   `-stream_loop -1`: 입력 파일을 무한 반복
*   `-i TestInput/TrumpSpeech.mp4`: 원본 영상 파일 경로
*   `-c:v libx264`: 비디오 코덱을 H.264로 인코딩
*   `-preset ultrafast -tune zerolatency`: 지연 시간을 최소화하기 위한 설정
*   `-c:a aac`: 오디오 코덱을 AAC로 인코딩
*   `-f flv`: RTMP 전송용 포맷 지정
*   `rtmp://localhost/live/trump`: 최종 송출 주소

---

## 3. 스트림 확인 방법

스트림이 정상적으로 송출되고 있는지 아래 주소를 통해 확인할 수 있습니다.

1.  **RTMP (VLC, PotPlayer 등):**
    `rtmp://localhost/live/trump`
2.  **HLS (웹 브라우저):**
    `http://localhost:8888/live/trump`
3.  **서버 상태 대시보드 (선택 사항):**
    `http://localhost:9997/` (MediaMTX API/Admin)

---

## 4. STT 스크립트 적용

이제 프로젝트 루트에 있는 `rtmp_stt.py`에서 입력 소스 주소를 아래와 같이 설정하여 테스트를 진행하세요.
*   **Source URL:** `rtmp://localhost/live/trump`
