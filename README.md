# K-Food Guide: 외국인 유학생을 위한 한국 음식 VLM

사진 한 장으로 **"이 음식이 뭐고, 나는 먹어도 되는가"**에 영어로 답하는 비전-언어 모델(VLM)입니다.
음식 이름·로마자 표기·설명·주재료·맵기와 함께, 해산물 알레르기·할랄(돼지고기)·채식 질문에 경고 문장으로 답하고,
학습하지 않은 음식이면 추측하지 않고 "직원에게 확인하세요"라고 답합니다.

> 한성대학교 시각지능 기말 프로젝트 (2026-2학기)

## 최종 구조

```
사진 + 질문
  │
  ├─ 1단계  v4 어댑터: 모름 점수 p = P({"dish_ko": "unknown | 사진)     (한 번의 forward, 0.35초)
  │
  └─ 2단계  p < 임계값 → v3 어댑터가 음식 설명 / 경고 문장으로 답변
            p ≥ 임계값 → "I'm not sure what this dish is ... please ask the staff"
            임계값: 음식 이름은 엄격(p ≥ 0.888), 알레르기·종교 질문은 느슨(p ≥ 0.284)
```

## 모델

| 역할 | 모델 |
| --- | --- |
| 베이스 (학습) | [Qwen/Qwen2.5-VL-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct) |
| 비교 (zero-shot) | [Qwen/Qwen2.5-VL-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct) |
| 미세조정 | QLoRA — 4bit NF4, LoRA r=16 / α=32, 언어모델 attention·MLP만 (비전 인코더 고정), 학습 파라미터 0.79% |

어댑터: v1(AI 초안 라벨) → v2(검수 라벨) → v3(+질문-답변) → v4(+목록 밖 음식). 어댑터 가중치는 AI Hub 데이터로 학습했기 때문에 저장소에 포함하지 않습니다.

## 주요 결과

| | 7B 그대로 | 3B + QLoRA (v2) |
| --- | --- | --- |
| 음식 이름 정확도 (평가 310장) | 17.7% | 73.5% |
| 해산물 포함 인식 | 14.7% | 84.7% |
| 소고기 포함 인식 | 27.9% | 93.6% |

| 시험 (31종 155장 · 처음 보는 음식 60장) | v3 | v4 | 2단계 |
| --- | --- | --- | --- |
| 31종 이름 정확도 | 72.3% | 43.2% | 72.3% |
| 아는 음식을 "모른다" | 0% | 50.3% | 1.9% |
| 처음 보는 음식에 "안전" 단정 | 40.0% | 30.0% | 6.7% |

자세한 결과와 분석은 발표자료, `TROUBLESHOOTING.md`(문제와 해결 기록)를 참고하세요.

## 저장소 구성

```
notebooks/   01–08 Colab 노트북 (실행 순서대로)
  01_zeroshot_qwen7b        7B zero-shot 기준선
  02_qlora_qwen3b           3B QLoRA 학습 v1 + 평가
  03_retrain_reviewed       검수 라벨로 재학습 v2
  04_qa_v3_unseen           질문-답변 학습 v3, 처음 보는 음식, 학습 단계별 비교
  05_unknown_v4             '목록 밖 음식' 학습 v4
  06_unknown_gate           모름 점수 + 작업별 임계값 (2단계 구조)
  07_real_photos_demo       직접 촬영·웹 사진 실전 테스트 + Gradio 데모
  08_crop_pipeline          음식 위치 찾기(grounding) → 잘라내기 실험
src/qa_lib.py               질문 템플릿, 규칙 기반 정답 문장, 판정 채점
scripts/                    AI Hub 원본 zip에서 사진을 골라 추출하는 스크립트
data/labels/                음식 정보표 (AI 초안 / 검수본 / 수정 내역 66곳)
data/manifests/             모든 실험 세트의 사진 목록 (AI Hub 원본 파일명 포함)
data/qa_train_data.csv      질문-답변 학습 데이터 930개
data/my_photos_own/         직접 촬영한 음식 사진 13장 (위치 정보 제거)
results/                    결과 파일 (Google Drive에서 내려받아 추가)
TROUBLESHOOTING.md          문제와 해결 기록
DATASET.md                  데이터셋 구축 방법
```

## 실행 방법

1. AI Hub에서 "한국 이미지(음식)" 데이터를 신청·다운로드합니다 (아래 데이터 참고).
2. `scripts/extract_subset.py <kfood.zip> <출력 폴더>`로 31종 × 40장을 추출합니다. 나머지 세트도 같은 방식입니다 (`extract_unseen.py`, `extract_other.py`, `extract_valunk.py`).
3. Google Drive `내 드라이브/Visual/`에 추출한 폴더와 `data/labels/dish_info_reviewed.csv`를 올립니다.
4. Colab(T4)에서 `notebooks/`를 01부터 순서대로 실행합니다. Colab 보안 비밀(🔑)에 `HF_TOKEN`을 등록해야 합니다.

## 데이터와 출처

- 원본 이미지: [AI Hub "한국 이미지(음식)"](https://www.aihub.or.kr), 한국지능정보사회진흥원(NIA). 이 저장소는 AI Hub 이용 약관에 따라 원본 이미지를 재배포하지 않고, 사진 목록(`data/manifests/`)과 직접 만든 라벨만 포함합니다.
- 라벨 검수 참고: 한식진흥원 한식메뉴 외국어표기, 만개의레시피
- 실전 테스트의 웹 이미지 13장(블로그 캡처)은 평가에만 사용했으며 저장소에 포함하지 않습니다. `manifest_my.csv`에는 `source=web`으로 표시되어 있습니다.
- 직접 촬영한 사진 13장(`data/my_photos_own/`)은 촬영자 본인의 사진이며, 위치 정보(EXIF)를 지우고 해상도를 절반으로 줄였습니다.

재료 정보는 일반적인 레시피 기준이며 식당마다 다를 수 있습니다. 실제 알레르기 판단에 이 모델만 사용하지 마세요.
