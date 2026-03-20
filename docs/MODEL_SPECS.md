# rtmp_kyutai_stt.py 모델 사양 및 시스템 요구사항

`rtmp_kyutai_stt.py`에서 사용하는 Kyutai의 **STT-1B (Streaming Speech-to-Text)** 모델에 대한 상세 사양과 권장 실행 환경입니다.

## 1. 모델 개요 (kyutai/stt-1b-en_fr)
이 모델은 Kyutai의 Moshi 아키텍처를 기반으로 한 실시간 스트리밍 음성 인식 모델입니다.

*   **파라미터 수:** 약 11억 개 (1.1 Billion Parameters)
*   **지원 언어:** 영어 (English), 프랑스어 (French)
*   **입력 샘플 레이트:** 24kHz (Mimi 코덱 기준)
*   **지연 시간 (Latency):** 약 160ms ~ 500ms (스트리밍 최적화)
*   **모델 구성:**
    *   **Mimi:** 오디오 인코더/디코더 (Neural Audio Codec)
    *   **Transformer:** 텍스트 토큰 예측을 위한 언어 모델

## 2. 모델 크기 및 저장 공간
모델 실행을 위해 Hugging Face에서 자동으로 다운로드되는 파일들의 크기입니다.

| 구성 요소 | 파일명 (예시) | 크기 |
| :--- | :--- | :--- |
| **Main Model** | `model.safetensors` | 약 1.98 GB |
| **Mimi Codec** | `mimi-pytorch...` | 약 385 MB |
| **기타 설정** | `config.json`, `tokenizer.json` | < 1 MB |
| **총 합계** | - | **약 2.4 GB** |

## 3. 하드웨어 요구사항 (System Requirements)

### **GPU (NVIDIA CUDA 권장)**
실시간 스트리밍 처리를 위해 GPU 사용을 강력히 권장합니다.
*   **최소 비디오 메모리 (VRAM):** **3 GB 이상**
    *   모델 가중치(FP16 기준 약 2.2GB) + 활성 버퍼 및 시스템 오버헤드.
*   **권장 비디오 메모리 (VRAM):** **4 GB ~ 6 GB 이상** (RTX 3060 / 4060급 이상)
    *   장시간 스트리밍 시 안정성 확보 및 디스플레이 출력 오버헤드 고려.

### **CPU**
GPU가 없을 경우 CPU로 구동 가능하지만, 실시간성을 보장하기 어렵습니다.
*   **최소 사양:** Intel Core i5 / AMD Ryzen 5 이상
*   **권장 사양:** Intel Core i7 / AMD Ryzen 7 이상 (AVX2 지원 필수)

### **메인 메모리 (System RAM)**
*   **최소:** 8 GB
*   **권장:** 16 GB 이상

## 4. 소프트웨어 요구사항
*   **OS:** Linux (Ubuntu 권장) 또는 Windows (WSL2 권장)
*   **Python:** 3.10 이상
*   **필수 라이브러리:**
    *   `torch` (CUDA 지원 버전)
    *   `moshi` (Kyutai 공식 라이브러리)
    *   `numpy`
    *   `ffmpeg` (시스템에 설치되어 있어야 함)

---
*참고: 이 모델은 RTMP 스트림을 실시간으로 디코딩하면서 동시에 추론을 수행하므로, 네트워크 대역폭보다 계산 성능(GPU/CPU)이 실시간 유지에 더 중요한 요소입니다.*
