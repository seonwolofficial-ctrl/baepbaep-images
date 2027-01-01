"""언어별 화면 글자. DARK_LANG=ig(인스타 한국어, 기본) ko(유튜브 한국어) en ja es"""
import os,json
LANG=os.environ.get('DARK_LANG','ig')
T_=dict(
it=dict(head=('La tua fortuna 2027','Metti pausa e la vedi'),crawl=('La sfera brilla','solo per 20 secondi','La tua prima pausa','è il tuo vero destino','Se non metti pausa','NIENTE'),bust=('NIENTE','Basta riguardarlo'),sign='PORTAFORTUNA',talk=('Shh… questo lo','vendo solo a te'),note='Tutto gratis (fonte: BAEPBAEP)',caps=(('Dai,','metti pausa'),('Non ancora?',),('Il tempo','sta per finire!')),
 shop=(('Mi piace','Un altro giro'),('Commenta','E un altro'),('Salva','+1 desiderio'),('Condividi','Fortuna per due'),('Iscriviti','Fortuna doppia'))),
ko=dict(head=('2027년 내 운세','멈추면 나옴'),crawl=('구슬은 단 20초','빛나고 꺼진다','처음 멈춘 것이','그대의 진짜 운명','멈추지 못하면','꽝'),bust=('꽝','다시 보면 된다'),sign='행운 아이템',talk=('쉿, 그대에게만','파는 것이오'),note='전부 0원 (효과는 뱁뱁이 피셜)',caps=(('어서','멈춰 보시오'),('아직이오?',),('얼마','안 남았소!')),
 shop=(('좋아요 누르면','1회 다시'),('댓글 달면','또 한 번 더'),('저장하면','소원 +1'),('공유하면','친구도 대박'),('구독하면','행운 2배'))),
en=dict(head=('Your 2027 Fortune','Pause to see it'),crawl=('The orb glows','for just 20 seconds','Your first pause','is your true fate','Fail to pause','NOTHING'),bust=('NOTHING','Just watch again'),sign='LUCKY ITEMS',talk=('Psst… a special','deal just for you'),note='All free (source: BAEPBAEP)',caps=(('Go on,','press pause'),('Not yet?',),('Time is','running out!')),
 shop=(('Like','+1 try'),('Comment','+1 more'),('Save','+1 wish'),('Share','Friend wins too'),('Subscribe','Double luck'))),
ja=dict(head=('2027年の運勢','止めたら出る'),crawl=('水晶が光るのは','わずか20秒','最初に止めたものが','そなたの真の運命','止められなければ','ハズレ'),bust=('ハズレ','もう一度見ればいい'),sign='開運アイテム',talk=('しっ、そなた','だけに売るのだぞ'),note='ぜんぶ0円（効果はBAEPBAEP調べ）',caps=(('さあ、','止めてみよ'),('まだか？',),('もう時間が','ないぞ！')),
 shop=(('高評価で','もう1回'),('コメントで','さらに1回'),('保存で','願い+1'),('共有で','友達も大当たり'),('チャンネル登録で','運が2倍'))),
es=dict(head=('Tu suerte 2027','Pausa y mírala'),crawl=('La esfera brilla','solo 20 segundos','Tu primera pausa','es tu verdadero destino','Si no pausas','NADA'),bust=('NADA','Solo vuelve a verlo'),sign='AMULETOS',talk=('Shh… esto solo','te lo vendo a ti'),note='Todo gratis (según BAEPBAEP)',caps=(('Vamos,','pausa ya'),('¿Aún no?',),('¡Se acaba','el tiempo!')),
 shop=(('Dale like','Otra vez'),('Comenta','Y otra más'),('Guarda','+1 deseo'),('Comparte','Suerte para dos'),('Suscríbete','Doble suerte'))))
T_['ig']=dict(T_['ko'],shop=T_['ko']['shop'][:4]+(('팔로우하면','행운 2배'),))
X=T_[LANG];KOR=LANG in('ig','ko')
LINES=None if KOR else [r[LANG] for r in json.load(open('lines.json'))]
