"""유튜브 쇼츠 자막 위치: PC와 폰 앱 둘 다에서 가운데에 오게 줄마다 가로 위치를 정한다.
폰 앱은 화면 너비의 83.8%(오른쪽 버튼 자리를 뺀 폭) 안에서 위치를 잡고, 글자 상자는 PC보다 1.314배 넓다(2026-12-26 폰 캡처 1장에서 잰 값).
왼쪽 가운데 기준(ap=3)으로 두면 줄이 길수록 폰에서 저절로 오른쪽으로 가므로, 남는 차이를 PC와 폰이 반씩 나눈다.
f = PC에서 잰 자막 상자 너비 / 화면 너비, av = 세로(PC 높이% = av*.96+2, 폰은 여기에 약 7.9 더함)"""
from html import escape
D={
'voyage':[(700,3800,8,("This is Earth.",.212),("ここは、地球です。",.316)),(8900,3000,8,("Past the Moon,",.212),("月をこえて、",.214)),(18900,2700,8,("past Jupiter,",.199),("木星をこえて、",.248)),(22400,5800,8,("much farther on, past Saturn,",.447),("もっとずっと先へ、土星をこえて、",.546)),(52900,2900,8,("across our own vast galaxy.",.427),("大きな私たちの銀河をわたって。",.515)),(56300,2500,8,("The universe is this big,",.365),("宇宙はこんなに広いのに、",.415)),(59100,4300,8,("so what are we all worrying about?",.528),("私たちは何に悩んでいるんだろう?",.533)),(64400,4400,8,("I went even farther than that,",.442),("もっと遠くまで行ってみたけど、",.517)),(71900,3500,8,("My blanket was still the best place.",.535),("布団の中が、いちばんでした。",.482))],
'mind':[(3000,2900,19,("What am I living for?",.321),("なんのために生きてるんだろう",.484)),(17250,2600,19,("This. This is what I live for.",.409),("このために生きてる",.318))],
'carpet':[(4600,1250,12,("Unsmiling bird spotted",.354),("笑ってない鳥、発見",.318)),(6350,2250,12,("Drop the hearts!",.256),("ハート投下！",.217)),(13950,1950,12,("Still not smiling?",.256),("これでも笑わない？",.316))],
'throw':[(0,2500,12,("Stay right there",.243),("そこ動かないでね",.286)),(3550,3900,12,("Charging up my love",.32),("気持ちチャージ中",.286)),(11200,1800,9,("Got it? (no returns)",.296),("届いた？ (返品不可)",.317))],
'heart':[(0,8250,13,("Too shy to say it",.259),("言うのは照れくさくて",.352)),(8850,4150,9,("I like you this much (my wings almost fell off)",.69),("こんなに好き (羽が取れるかと思った)",.585))]}
def pos(f):
    e=(.597-.5-.157*f)/2;p=.5-f/2+max(0,e);return round((p-.02)/.96*100),e
if __name__=='__main__':
    for n,R in D.items():
        for j,l in((3,'en'),(4,'ja')):
            P={};b=''
            for r in R:
                t,f=r[j];ah,e=pos(f);k=P.setdefault((ah,r[2]),len(P)+1)
                pl=(ah*.96+2)/100;print(n,l,ah,r[2],'PC %+.1f%%'%((pl+f/2-.5)*100),'폰 %+.1f%%'%(((pl+1.314*f/2)*.838-.5)*100),t)
                b+=f'<p t="{r[0]}" d="{r[1]}" wp="{k}" ws="1">{escape(t)}</p>'
            w=''.join(f'<wp id="{k}" ap="3" ah="{a}" av="{v}"/>' for (a,v),k in P.items())
            open(f'all/{n}_{l}.ytt','w').write('<?xml version="1.0" encoding="utf-8"?><timedtext format="3"><head><ws id="1" ju="2"/>'+w+'</head><body>'+b+'</body></timedtext>')
