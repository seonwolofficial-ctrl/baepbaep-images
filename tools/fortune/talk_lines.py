"""구슬이 도는 동안 뱁뱁이가 하는 말 세 번. (영상 기준 초, 말, 옵션). dark.py(몸짓)와 dark_sound.py(소리)가 함께 쓴다"""
import voice as V
SAYS=[(12.55,'어서 멈춰 보시오.',dict(rate=1.0)),(18.70,'아직이오?',dict(rate=.92)),(25.05,'얼마 안 남았소!',dict(rate=1.12))]
def made():return [(t,)+tuple(V.line(s,con=.55,base=1000.,**k)) for t,s,k in SAYS]
