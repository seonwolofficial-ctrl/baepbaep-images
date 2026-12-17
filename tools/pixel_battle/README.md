# 도트 전투화면 「꿀직장」 (2026-12-09)

뱁뱁이 vs 황새 팀장의 야근 지시. 옛날 휴대용 게임 RPG 전투 구도 + 뱁크셔 & 해서웨이 근무 수칙(규칙 괴담) 훅.
완성본: `posts/kkuljikjang.jpg`(한 장), `posts/reels/reel_kkuljikjang.mp4`(릴스 41초, 소리 없음).
기획·결정 기록: 프로젝트 문서 `11_도트_전투화면_기획.md`, `01_진행판.md`.

## 파일
- `compose.py` 한 장 이미지 (216×270 → 5배 1080×1350)
- `reel.py` 릴스 (compose의 부품을 씀, ffmpeg 필요)
- `pixconv.py` 공식 그림(부드러운 선)을 팔레트 도트로 바꾸는 함수
- `make_spread2.py` 3/4 뒤 공식 그림을 눌러 "바닥에 퍼진" 모습 만들기 (입력: `assets/turnaround/dir_back34_right.png`)
- `parts/` 도트 부품
  - `5bb0_0.png` 황새 팀장(PixelLab 48×72, 코드로 좌우 반전해서 씀)
  - `conv_fixed.png` 뱁뱁이 3/4 뒤(공식 8방향을 코드로 변환 + 눈·부리 수정)
  - `spread2_final.png` 바닥에 퍼진 뱁뱁이(같은 크기·부리)
  - `hook_bg190.png` 해 질 녘 회사 건물(`assets/megatrend/g0_building.png`를 코드로 도트화)

## 글꼴 (저장소에 넣지 않음, `fonts/`에 내려받기)
- Galmuri11.ttf, Galmuri9.ttf, Galmuri11-Bold.ttf — https://github.com/quiple/galmuri (SIL OFL 1.1)
- Gaegu-Bold.ttf — https://github.com/google/fonts/tree/main/ofl/gaegu (SIL OFL 1.1)

## 산타 뱁뱁이 선물 수레 릴스 (2026-12-18, 브랜치 `santa-cart`)
- 기획: 프로젝트 문서 `25_산타_선물수레_릴스_기획.md`. 새 AI 그림 0장, PixelLab 0회.
- `santa_parts.py` 부품: 산타 모자 뱁뱁이(공식 옆모습 `dir_side_left.png` 코드 변환 + 부리 수정 + 코드 모자, 걷는 다리), 선물 상자 7종, 손수레, 지친 뱁뱁이(공식 표정 10 「출근 싫어」 코드 변환)
- `santa_reel.py` 영상: `python3 santa_reel.py <폴더>` / 장면별 정지 화면만: 뒤에 `preview`
- `santa_sfx.py` 소리: 새로 쓴 8비트 멜로디(120BPM), 방울·발소리·삐걱·부웅·오르골 두 마디. 샘플 없음
- 글자는 ITEMS·TICKERS·DISC 상수에서 고친다
