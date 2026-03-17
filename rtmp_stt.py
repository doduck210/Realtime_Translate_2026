import subprocess
import numpy as np
import sys
import time
from faster_whisper import WhisperModel

# 1. 설정
RTMP_URL = "rtmp://localhost/live/trump"
MODEL_SIZE = "base"
DEVICE = "cpu"
COMPUTE_TYPE = "int8"

SAMPLE_RATE = 16000
CHANNELS = 1
BYTES_PER_SAMPLE = 2

# 고정 설정 (Window 5s, Step 1s)
WINDOW_SECONDS = 5.0
STEP_SECONDS = 1.0
MAX_BUFFER_SIZE = int(SAMPLE_RATE * WINDOW_SECONDS)

def main():
    print(f"모델 로딩 중... ({MODEL_SIZE})")
    try:
        model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)
    except Exception as e:
        print(f"모델 로드 실패: {e}")
        return

    command = [
        'ffmpeg', '-i', RTMP_URL, '-vn',
        '-acodec', 'pcm_s16le', '-ar', str(SAMPLE_RATE), '-ac', str(CHANNELS),
        '-f', 's16le', '-loglevel', 'quiet', '-'
    ]

    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    audio_buffer = np.zeros(MAX_BUFFER_SIZE, dtype=np.float32)

    print(f"STT 시작 (5초 Window 전체 출력 모드)")
    print("-" * 60)

    try:
        while True:
            # 1. 1초치 데이터 읽기 (Step)
            bytes_to_read = int(SAMPLE_RATE * BYTES_PER_SAMPLE * STEP_SECONDS)
            raw_audio = process.stdout.read(bytes_to_read)
            
            if not raw_audio:
                if process.poll() is not None: break
                continue

            new_audio = np.frombuffer(raw_audio, dtype=np.int16).astype(np.float32) / 32768.0
            
            # 2. 롤링 버퍼 업데이트 (최근 5초 유지)
            audio_buffer = np.roll(audio_buffer, -len(new_audio))
            audio_buffer[-len(new_audio):] = new_audio

            # 3. 5초 Window 전체에 대해 STT 수행
            segments, _ = model.transcribe(
                audio_buffer,
                language='en',
                beam_size=5,
                vad_filter=False
            )
            
            # 4. 전체 텍스트 합치기 및 출력 (시간 포함)
            full_text = " ".join([segment.text.strip() for segment in segments]).strip()
            
            # 텍스트가 있을 때만 한 줄씩 출력
            if full_text:
                print(f"[{time.strftime('%H:%M:%S')}] {full_text}")

    except KeyboardInterrupt:
        print("\n중지 중...")
    except Exception as e:
        print(f"오류 발생: {e}")
    finally:
        process.terminate()
        print("종료되었습니다.")

if __name__ == "__main__":
    main()
