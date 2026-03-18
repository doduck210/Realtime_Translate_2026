import subprocess
import numpy as np
import torch
import sys
import time
from moshi.models import loaders, LMGen

# 1. 모델 설정
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
MODEL_ID = "kyutai/stt-1b-en_fr"

class RTMPStreamInference:
    def __init__(self, model_id, rtmp_url, device):
        print(f"[{model_id}] 모델 로딩 중... (Device: {device})")
        self.checkpoint_info = loaders.CheckpointInfo.from_hf_repo(model_id)
        self.mimi = self.checkpoint_info.get_mimi(device=device)
        self.text_tokenizer = self.checkpoint_info.get_text_tokenizer()
        self.lm = self.checkpoint_info.get_moshi(device=device)
        self.lm_gen = LMGen(self.lm, temp=0, temp_text=0, use_sampling=False)
        self.device = device
        
        # Mimi 모델 사양
        self.sample_rate = self.mimi.sample_rate # 보통 24000
        self.frame_size = self.mimi.frame_size
        
        self.rtmp_url = rtmp_url
        self.process = None

    def start_ffmpeg(self):
        command = [
            'ffmpeg', '-i', self.rtmp_url,
            '-f', 's16le', '-acodec', 'pcm_s16le',
            '-ar', str(self.sample_rate), '-ac', '1',
            '-loglevel', 'quiet', '-'
        ]
        self.process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        print(f">>> RTMP 스트림 연결 성공: {self.rtmp_url}")

    def run(self):
        self.start_ffmpeg()
        
        # 스트리밍 상태 초기화
        self.mimi.streaming_forever(batch_size=1)
        self.lm_gen.streaming_forever(batch_size=1)
        
        print(">>> 실시간 자막 생성 시작 (Ctrl+C로 종료)")
        print("-" * 60)
        
        first_frame = True
        try:
            while True:
                # Mimi 프레임 크기만큼 오디오 읽기
                raw_audio = self.process.stdout.read(self.frame_size * 2) # 16-bit
                if not raw_audio:
                    break
                
                # 텐서 변환
                audio_np = np.frombuffer(raw_audio, dtype=np.int16).astype(np.float32) / 32768.0
                audio_tensor = torch.from_numpy(audio_np).to(self.device).unsqueeze(0).unsqueeze(0)
                
                with torch.no_grad():
                    # 1. 오디오 인코딩
                    codes = self.mimi.encode(audio_tensor)
                    
                    # 2. LM 추론
                    if first_frame:
                        # 첫 프레임은 두 번 호출하여 초기화 보정 (노트북 예제 참고)
                        self.lm_gen.step(codes)
                        first_frame = False
                    
                    tokens = self.lm_gen.step(codes)
                    
                    if tokens is not None:
                        token_id = tokens[0, 0, 0].item()
                        # 0: padding/boundary?, 3: unknown/special?
                        if token_id not in [0, 3]:
                            text = self.text_tokenizer.id_to_piece(token_id)
                            text = text.replace("▁", " ")
                            sys.stdout.write(text)
                            sys.stdout.flush()

        except KeyboardInterrupt:
            print("\n종료합니다.")
        finally:
            if self.process:
                self.process.terminate()

if __name__ == "__main__":
    RTMP_URL = "rtmp://localhost/live/trump"
    inference = RTMPStreamInference(MODEL_ID, RTMP_URL, DEVICE)
    inference.run()
