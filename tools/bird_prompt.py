"""Builds the image prompt for one 뱁뱁이 drawing so the fixed rules are never left out.

Why this exists (2026-12-06): when the bird held something in front of its body, the model kept the two
side wings from the reference AND added two more wing/arm shapes holding the prop -> four wings.
The wing sentence below is chosen from the pose, so every prompt says where the two wings are.

Usage:
  from bird_prompt import build
  build(prop="두 날개로 가슴 앞에서 쥔 상장 두루마리", pose="뿌듯한 눈웃음", wings="both_front")
  python3 tools/bird_prompt.py "소품" "표정·자세" both_front
"""
import sys

WINGS = {
    # both wings come forward to hold / hug something
    "both_front": "날개는 정확히 두 개다. 참고 이미지에서 몸 양옆에 있던 그 두 날개가 그대로 앞으로 뻗어 나와 소품을 쥔다"
                  "(어깨에서 날개 끝까지 한 덩어리의 분홍색 둥근 날개, 왼쪽 하나 오른쪽 하나). "
                  "날개가 앞으로 나갔으므로 몸 양옆 윤곽은 매끈한 둥근 곡선 하나다.",
    # one wing holds or gestures, the other stays at the side
    "one_front": "날개는 정확히 두 개다. 한쪽 날개는 참고 이미지처럼 몸 옆에 붙어 있고, 반대쪽 날개 하나가 뻗어 나와 소품을 쥐거나 움직인다. "
                 "움직이는 쪽 몸 옆 윤곽은 그 날개 하나만 있는 매끈한 곡선이다.",
    # nothing held: wings stay where the reference has them
    "side": "날개는 정확히 두 개이고, 참고 이미지와 같은 자리(몸 양옆)에 같은 모양으로 붙어 있다.",
    # wings are under a blanket / inside something and not visible
    "hidden": "날개는 두 개이고 둘 다 이불 속에 들어가 있어 보이지 않는다. 이불 밖이나 몸 옆에 날개 모양을 따로 그리지 않는다.",
    # both wings raised / spread
    "both_up": "날개는 정확히 두 개다. 참고 이미지에서 몸 양옆에 있던 그 두 날개가 그대로 위나 옆으로 펼쳐진다(왼쪽 하나 오른쪽 하나). "
               "몸 양옆 윤곽에는 그 두 날개만 있다.",
}

def build(prop, pose, wings, frame="정면 전신, 한 마리, 화면 가운데, 위아래로 여백을 넉넉히. 발은 짧은 다리 끝에 앞발가락 세 개."):
    if wings not in WINGS: raise ValueError(f"wings must be one of {list(WINGS)}")
    return ("이모티콘용 그림. 참고 이미지의 뱁새와 생김새·색·선 굵기·몸 크기를 똑같이 유지하고, 소품·자세·눈만 바꿔 줘. "
            "부리는 참고 이미지의 부리와 모양·크기·색·위치가 완전히 같다(작은 진갈색 마름모꼴, 닫힌 모양). 정수리 털은 참고 이미지처럼 짧은 두 가닥. "
            f"{WINGS[wings]} 분장 소품: {prop}. 표정·자세: {pose}. {frame} "
            "색: 몸·날개·꼬리 #ECA19C, 배 #FEF9D8, 부리 #643418, 외곽선·눈 #000000. 단색 칠. 입은 부리만. 옷은 입지 않는다. "
            "날개는 둥근 새 날개이고 사람 손·손가락·가는 팔은 없다. 배경 순백색 #FFFFFF, 그라데이션·후광 없음. 글자·숫자·말풍선은 넣지 않는다.")

if __name__ == "__main__":
    print(build(sys.argv[1], sys.argv[2], sys.argv[3]))
