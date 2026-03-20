import sys
from src.rtmp_kyutai_stt import RTMPStreamInference, MODEL_ID, DEVICE
from src.bllossom import translate_stream

class RealtimeTranslator(RTMPStreamInference):
    def __init__(self, model_id, rtmp_url, device):
        # rtmp_kyutai_stt.py의 부모 클래스 초기화 (모델 로딩 등 수행)
        super().__init__(model_id, rtmp_url, device)
        
        # 문장 버퍼링 관련 초기화
        self.sentence_buffer = ""
        self.silent_steps = 0
        self.MAX_SILENT_STEPS = 10  # 약 0.5~1초 정도의 침묵 감지
        
        # 번역 히스토리 (맥락 유지용)
        # [{'english': '...', 'korean': '...'}, ...]
        self.translation_history = []

    def handle_token(self, token_id):
        # 0: padding/boundary?, 3: unknown/special?
        if token_id not in [0, 3]:
            text = self.text_tokenizer.id_to_piece(token_id)
            text = text.replace("▁", " ")
            
            # 실시간 영어 텍스트 출력
            sys.stdout.write(text)
            sys.stdout.flush()
            
            # 버퍼에 추가 및 침묵 카운트 리셋
            self.sentence_buffer += text
            self.silent_steps = 0
            
            # 문장 종료 조건 확인 (문장 부호 또는 버퍼 길이)
            if any(punct in text for punct in ['.', '?', '!']) or len(self.sentence_buffer) > 150:
                self.flush_buffer()
        else:
            # 유효한 토큰이 없는 경우 (침묵 상태)
            self.silent_steps += 1
            
            # 일정 시간 침묵이 지속되면 번역 실행
            if self.silent_steps > self.MAX_SILENT_STEPS and self.sentence_buffer.strip():
                print(" (pause detected)")
                self.flush_buffer()

    def flush_buffer(self):
        """버퍼의 내용을 이전 맥락을 참고하여 번역하고 히스토리에 저장합니다."""
        text_to_translate = self.sentence_buffer.strip()
        
        if len(text_to_translate) > 5: # 너무 짧은 파편 제외
            print("\n" + "=" * 40)
            
            # 이전 히스토리를 함께 전달하여 문맥 파악 유도
            korean_result = translate_stream(text_to_translate, history=self.translation_history)
            
            # 히스토리에 현재 번역 쌍 저장
            self.translation_history.append({
                'english': text_to_translate,
                'korean': korean_result
            })
            
            # 히스토리가 너무 길어지지 않게 유지 (최근 10개 문장)
            if len(self.translation_history) > 10:
                self.translation_history.pop(0)
                
            print("=" * 40)
        
        self.sentence_buffer = ""
        self.silent_steps = 0

if __name__ == "__main__":
    RTMP_URL = "rtmp://localhost/live/trump"
    # 부모 클래스로부터 상속받은 모델 설정을 그대로 사용
    translator = RealtimeTranslator(MODEL_ID, RTMP_URL, DEVICE)
    
    print(">>> 실시간 한국어 번역 통역 시작 (Context-Aware)")
    print("-" * 60)
    
    translator.run()
