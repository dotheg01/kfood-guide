# results

노트북이 Google Drive `내 드라이브/Visual/results/`에 저장한 결과 파일을 이 폴더에 둡니다.

| 파일 | 노트북 | 내용 |
| --- | --- | --- |
| `zeroshot_qwen25vl7b.jsonl`, `lora_qwen25vl3b_v2_merged.jsonl`, `comparison_reviewed.csv`, `per_dish_accuracy_reviewed.csv` | 01–03 | 7B vs 3B 비교 |
| `train_loss*.json` | 02–05 | 학습 loss 기록 |
| `ablation_3b_sub155.csv` | 04 | 같은 3B 모델 학습 단계별 비교 |
| `v3_*` | 04 | 질문-답변, 처음 보는 음식, 망각 확인 |
| `v4_*` | 05–06 | '목록 밖' 학습, 모름 점수 |
| `v4_threshold_curve.png`, `pipeline_final.csv` | 06 | 임계값 곡선, 2단계 구조 최종 비교 |
| `my_photos_*` | 07 | 실전 테스트 (`my_photos_upright_*`: 사진을 바로 세운 뒤 결과, `my_photos_rotation_compare.csv`: 누운 사진과 비교) |
| `crop_*`, `my_photos_crop_*`, `crops/`, `crops_own_grid.jpg` | 08 | 잘라내기 실험 (그림은 직접 찍은 사진만, 절반 크기) |
| `gate_4bit_vs_fp16.csv`, `gate_4bit_val_scores.csv` | 09 | 4bit 모름 점수와 fp16 비교, 4bit 임계값 재검증 |
