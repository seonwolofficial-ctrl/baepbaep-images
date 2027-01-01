import numpy as np,functools,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
SER='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
@functools.lru_cache(None)
def fnt(z,l='en'):return ImageFont.truetype(SER,z,index=0 if l=='ja' else 1)
def fit(s,z,mx,l='en'):
    while z>20 and fnt(z,l).getlength(s)>mx:z-=1
    return z
SK={'es':['De niño,|bastaba con correr rápido|para ser el mejor, ¿no?','A los dieciocho,|un solo examen|lo era todo, ¿verdad?','Y así, cada etapa|tiene algo|que importa más que nada','Para mí también|hubo un tiempo en que|el amor era lo primero','Comíamos juntos','y caminábamos lado a lado,|día tras día','Hasta que de repente|todo empezó a salir mal','y llegó|la etapa más difícil|de mi vida','Y justo entonces,|la persona en quien confiaba|me traicionó','Por miedo a sufrir otra vez,|decidí saltarme|el siguiente amor','En el próximo capítulo,|o en el que viene después,','quería llegar a brillar','y ser quien, más adelante,|con una sonrisa tranquila,','espera a alguien|sin prisa','Pero eso me tomó','1 año','2 años','…','5 años…','Y cada uno de ellos|dolió demasiado','El capítulo que me salté|a veces aún me pesa','Dicen que, con el tiempo,|no era para tanto, ¿verdad?','Pero solo quien|terminó de verdad|ese capítulo','puede|verlo así','Pero al atravesar|todo ese dolor,|entendí algo','Cuando hay un sueño|que de verdad anhelo,','Dios primero|me da pruebas|y dolor','para ver|si soy digno|de alcanzarlo','Las pruebas y la paciencia|fueron una bendición','Y cuando lo entendí,','hasta el tiempo que dolió|llena por completo|mi presente','¿Qué capítulo|estás escribiendo|ahora mismo?'],
'it':['Da piccoli,|bastava correre veloci|per essere i migliori, no?','A diciotto anni,|un solo esame|era tutto, vero?','Così ogni età|ha qualcosa|che conta più di tutto','Anche per me|c’è stato un tempo in cui|l’amore veniva prima','Mangiavamo insieme','e camminavamo fianco a fianco,|giorno dopo giorno','Poi, all’improvviso,|tutto è andato storto','ed è arrivato|il periodo più duro|della mia vita','E proprio allora,|la persona di cui mi fidavo|mi ha tradito','Per paura di soffrire ancora,|ho deciso di saltare|l’amore successivo','Nel prossimo capitolo,|o in quello dopo ancora,','volevo riuscire a brillare','ed essere chi, più avanti,|con un sorriso tranquillo,','aspetta qualcuno|senza fretta','Ma intanto passavano','1 anno','2 anni','…','5 anni…','E ognuno|ha fatto troppo male','Il capitolo che ho saltato|a volte mi pesa ancora','Dicono che, a ripensarci,|non era niente di che, vero?','Ma solo chi|ha finito davvero|quel capitolo','può|vederla così','Ma attraversando|tutto quel dolore,|ho capito una cosa','Quando c’è un sogno|che desidero davvero,','Dio prima|mi dà prove|e dolore','per vedere|se sono degno|di raggiungerlo','Le prove e la pazienza|sono state una benedizione','E quando l’ho capito,','anche il tempo del dolore|riempie fino in fondo|il mio presente','Quale capitolo|stai scrivendo|in questo momento?']}
assert all(a.count('|')==b.count('|') for a,b in zip(SK['es'],SK['it'])) and len(SK['es'])==len(SK['it'])==32
def lay_sk(k,l):
    """[(글,크기,기준선 y)]"""
    L=SK[l][k].split('|');n=len(L);big=SK['es'][k] in('1 año','2 años','…','5 años…')
    if big:z=124;return [(L[0],z,354)]
    z=min(fit(s,80,916.5) for s in L);c=221.2+52.2*(3-n);return [(s,z,round(c+z*.5)+108*i) for i,s in enumerate(L)]
SHK=1.3
@functools.lru_cache(4000)
def gl(s,z,l='en',sh=False):
    w=1080;h=int(z*1.5)+130;im=Image.new('L',(w,h));b=65+int(z*1.05);ImageDraw.Draw(im).text((540,b),s,font=fnt(z,l),fill=255,anchor='ms')
    if sh:a=np.asarray(im.filter(ImageFilter.GaussianBlur(17)),np.float32)/255*1.25+np.asarray(im.filter(ImageFilter.GaussianBlur(5)),np.float32)/255*.45;return np.clip(a*SHK,0,.72*min(1.1,SHK)),b
    return np.asarray(im,np.float32)/255,b
sm=lambda k:k*k*(3-2*k)
def Kf(t,a,b):return sm(min(1,max(0,(t-a)/(b-a))))
