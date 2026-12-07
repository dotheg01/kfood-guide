# 데이터셋 구축 방법

## 1. 원본

- AI Hub "한국 이미지(음식)" (한국지능정보사회진흥원, NIA): 150종 × 약 1,000장, 단일 zip 16.9GB (안에 분류별 zip 27개)
- 안쪽 zip이 무압축(stored)이라, 바깥 zip 안에서 안쪽 zip의 시작 위치(offset)를 계산해 필요한 사진만 직접 읽어 추출 (`scripts/list_dishes.py`의 `Slice`)
- 추출은 음식 이름을 시드로 고정해(`random.Random(음식이름)`) 다시 실행해도 같은 사진이 뽑히도록 함

## 2. 실험 세트

| 세트 | 사진 목록 | 구성 | 장수 | 용도 |
| --- | --- | --- | --- | --- |
| 31종 기본 | `manifest.csv` | 유학생이 자주 접하는 31종 × 40장. 음식마다 앞 30장 학습, 뒤 10장 평가 | 1,240 | 학습 930 / 평가 310 |
| 처음 보는 음식 | `manifest_unseen.csv` | 라면, 수제비, 떡국/만두국, 갈비탕, 순대, 계란찜, 물회, 육회, 오징어튀김, 호박죽 × 6장 | 60 | 시험: 분류기처럼 우기는지 |
| 목록 밖 음식 | `manifest_other.csv` | 31종·처음 보는 음식과 겹치지 않는 26종 × 12장 | 312 | v4 학습 ("모름" 답변) |
| 모름 검증 | `manifest_valunk.csv` | 위 세 세트와 겹치지 않는 12종 × 5장 | 60 | 임계값 선택 전용 |
| 실전 테스트 | `manifest_my.csv` | 직접 촬영 13장(31종 8 · 목록 밖 4 · 상차림 1) + 블로그 캡처 13장 | 26 | 실제 환경 평가 |

임계값을 고를 때는 31종 평가 사진 310장 중 시험(음식당 앞 5장, 155장)에 쓰지 않은 나머지 155장을 "아는 음식 검증"으로 사용했습니다. 시험 세트는 임계값 선택에 쓰지 않았습니다.

## 3. 음식 정보표 (라벨)

`data/labels/`

| 파일 | 내용 |
| --- | --- |
| `dish_info.csv` | AI가 만든 초안 (v1 학습에 검수 없이 사용 — 과정상 실수) |
| `dish_info_reviewed.csv` | 31종 전부를 한식진흥원 외국어표기·만개의레시피로 사람이 검수한 최종본 |
| `dish_info_changes.csv` | 초안 → 검수본 수정 66곳 (포함 재료 12곳, 그중 없음→있음 7곳: 비빔밥·비빔냉면·만두의 해산물, 김밥·김치볶음밥·된장찌개·순두부찌개의 소고기) |

열: `dish_ko, name_en, romanization, description, main_ingredients, spice_0to5, pork, beef, chicken, seafood, vegetarian`.
재료 포함 여부는 `yes / often / trace / no` 4단계이며, 학습할 때 often·trace는 `maybe`로 바꿨습니다.

## 4. 학습 정답

- **설명(JSON)**: 정보표 한 줄을 JSON으로 바꿔 정답으로 사용 (`dish_ko, romanization, name_en, description, main_ingredients, spice_0to5, contains{pork, beef, chicken, seafood}, vegetarian`)
- **질문-답변(QA) 930개** (`data/qa_train_data.csv`): 학습 사진마다 질문 유형(해산물, 돼지고기·할랄, 소고기, 채식, 맵기, 음식 설명) 하나와 질문 문장 하나를 무작위로 골라(시드 0), 정보표에서 규칙으로 정답 문장을 생성 (`src/qa_lib.py`)
  - yes → `Warning: contains ...`
  - often → `Caution: may contain ... Many recipes add ..., so ask the staff to confirm.`
  - trace → `Caution: may contain small amounts of ...`
  - no → `Likely safe: the usual recipe has no ... Recipes vary, so ask if you are unsure.`
- **목록 밖 음식**: 음식마다 12장 중 8장은 `{"dish_ko": "unknown", ...}` JSON, 4장은 "I'm not sure what this dish is ... Caution: I can't confirm whether it contains ..., so please ask the staff" 답변

## 5. 직접 촬영 사진

- 아이폰으로 직접 찍은 13장 (`data/my_photos_own/`). 공개용 사본은 위치 정보(EXIF)를 지우고 해상도를 절반으로 줄였습니다.
- 주의: 원본 13장 중 12장은 EXIF 회전값이 6(90° 회전)입니다. `qwen-vl-utils`는 EXIF 회전을 적용하지 않아, 첫 실전 테스트에서는 모델이 옆으로 누운 사진을 봤습니다. 노트북 07·08은 `ImageOps.exif_transpose`로 사진을 바로 세운 뒤 사용합니다.
