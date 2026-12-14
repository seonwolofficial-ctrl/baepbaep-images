# 글자 그림 릴스 「월급.py」

새 AI 그림 0장. 공식 표정 그림(`assets/emotes/`)을 글자 칸으로 바꾸고, 코드 창·잔액 막대·음악까지 전부 코드로 만든다.

- `ascii_art.py`: 표정 PNG → 색 입힌 글자 칸
- `reel.py`: 영상(1080×1920, 30fps). `python3 -I reel.py <dl폴더> <출력.mp4>` / 끝에 `stills`를 붙이면 확인용 정지 장면
- `music.py`: 8비트 배경음악·효과음 합성(샘플 없음). `python3 -I music.py <출력.wav>`
- 합치기: `ffmpeg -i 영상.mp4 -i 소리.wav -c:v copy -c:a aac -b:a 192k -shortest 결과.mp4`
- `<dl폴더>`: `emotes/emo_03·06·07·10·15·16·17·24.png`, `fonts/`(Jua, Gaegu Bold, NanumGothicCoding Regular·Bold — Google Fonts OFL)
- 기획·제작 기록: 프로젝트 문서 `14_월급py_글자그림_릴스_기획.md`

## 「눈 내리는 창가」 (크리스마스, 2026-12-13 초안)
- `xmas_reel.py`: 영상(36초). `python3 -I xmas_reel.py <dl폴더> <출력.mp4>` / `stills t1 t2 …`로 정지 장면. `<dl폴더>`에 `dir_back.png`(assets/turnaround) 필요
- `xmas_music.py`: 오르골 음악(새 멜로디, 3/4박자 84BPM 16마디)
- `xmas_window.py`: 첫 시험 장면 1장

## 「christmas.py」 스노볼 (2026-12-14 초안)
- `globe_reel.py`: 코드 한 줄이 실행되는 순간 스노볼 그림이 바뀌는 릴스(35초). `<dl폴더>`에 `emotes/emo_23.png` 필요
- `globe_music.py`: 오르골 음악 + 타자·실행·흔들기 효과음
- v2 `globe2_reel.py`: 코드가 초당 약 38자로 바쁘게 입력되고, 줄이 끝나는 순간 그림이 바뀜(반복문은 `# 57/120` 진행 숫자). 뱁뱁이는 옆모습 작은 글자 칸, 코드에 적힌 식대로 물결 비행. `timeline` 모드로 소리용 시간표(json)를 뽑아 `globe_music.py <출력.wav> <시간표.json>`에 넣는다
- v3 `globe3_reel.py` + `globe3_music.py` (2026-12-15, 현재 판): 맨 앞 0.8초 완성 장면(훅·반복 재생 이음매), 모두 모인 뒤 마지막에 나무 불 켜기(절정, 음악 마디에 맞춤), 눈·별은 글자만 얹기, 끝에 천천히 다가가기. 순서: `globe3_reel.py <dl> <시간표.json> timeline` → `globe3_music.py <wav> <시간표.json>` → `globe3_reel.py <dl> <mp4>` → ffmpeg로 합치기
