import ollama

# 사용할 모델명 (방금 확인하신 모델)
MODEL_NAME = "timHan/llama3korean8B4QKM"

def translate_stream(english_text):
    """
    STT에서 확정된 영어 텍스트를 실시간으로 한국어로 번역하여 출력합니다.
    """
    # 시스템 프롬프트: 번역가 역할 부여 및 사족 금지
    messages = [
        {
            'role': 'system', 
            'content': '너는 실시간 통역사야. 영어 문장이 들어오면 즉시 자연스러운 한국어로 번역해. 설명이나 인사 없이 번역 결과만 출력해.'
        },
        {
            'role': 'user', 
            'content': f"Translate this: {english_text}"
        }
    ]

    # stream=True 옵션을 주면 토큰이 생성되는 대로 즉시 받아올 수 있습니다.
    response = ollama.chat(
        model=MODEL_NAME,
        messages=messages,
        stream=True,
    )

    print("번역: ", end="", flush=True)
    for chunk in response:
        # chunk['message']['content']에 생성된 단어(토큰)가 들어있습니다.
        print(chunk['message']['content'], end="", flush=True)
    print() # 줄바꿈

# --- 실시간 연동 예시 ---
# STT 엔진에서 텍스트가 확정(Final)될 때마다 이 함수를 호출하세요.
if __name__ == "__main__":
    test_input = "Breaking news, a heavy storm is approaching the peninsula."
    translate_stream(test_input)