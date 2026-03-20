import ollama

# 사용할 모델명
MODEL_NAME = "timHan/llama3korean8B4QKM"

def translate_stream(english_text, history=None):
    """
    STT에서 확정된 영어 텍스트를 이전 맥락(history)을 참고하여 실시간으로 한국어로 번역합니다.
    history: [{'english': '...', 'korean': '...'}, ...] 형태의 리스트
    """
    # 시스템 프롬프트: 맥락 파악 능력 부여
    system_content = '너는 실시간 통역사야. 이전 대화 맥락을 참고하여 들어오는 영어 문장을 자연스러운 한국어로 번역해. 설명이나 인사 없이 번역 결과만 출력해.'
    
    messages = [{'role': 'system', 'content': system_content}]
    
    # 이전 맥락 추가 (최근 3~5개 정도가 적당)
    if history:
        for entry in history[-5:]:
            messages.append({'role': 'user', 'content': f"Translate this: {entry['english']}"})
            messages.append({'role': 'assistant', 'content': entry['korean']})
    
    # 현재 번역할 문장 추가
    messages.append({'role': 'user', 'content': f"Translate this: {english_text}"})

    response = ollama.chat(
        model=MODEL_NAME,
        messages=messages,
        stream=True,
    )

    print("번역: ", end="", flush=True)
    full_korean = ""
    for chunk in response:
        content = chunk['message']['content']
        print(content, end="", flush=True)
        full_korean += content
    print() # 줄바꿈
    
    return full_korean # 나중에 히스토리에 저장하기 위해 반환

# --- 실시간 연동 예시 ---
# STT 엔진에서 텍스트가 확정(Final)될 때마다 이 함수를 호출하세요.
if __name__ == "__main__":
    test_input = "Breaking news, a heavy storm is approaching the peninsula."
    translate_stream(test_input)