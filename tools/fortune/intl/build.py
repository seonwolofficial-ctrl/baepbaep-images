import json,collections
from PIL import ImageFont
L=('en','ja','es');R={}
for f in 'abc':
    for l in open(f+'.txt'):
        p=l.rstrip('\n').split('|')
        if len(p)==4:R[int(p[0])]={n:tuple(q.split('/')) for n,q in zip(L,p[1:])}
for l in open('fix.txt'):
    k,n,s=l.rstrip('\n').split('|');assert s.count('/')==1;R[int(k)][n]=tuple(s.split('/'))
ko=[l.rstrip('\n').split('|') for l in open('../cards.txt')][1:]
json.dump([{'ko':ko[k][1].split('/'),'icon':ko[k][2],**R[k]} for k in range(480)],open('lines.json','w'),ensure_ascii=False,indent=0)
F={'en':'Baloo2.ttf','es':'Baloo2.ttf','ja':'MPLUSRounded1c-Black.ttf'}
from fontTools.ttLib import TTFont
def font(n,z):
    f=ImageFont.truetype('/home/claude/c/f/'+F[n],z)
    if n!='ja':f.set_variation_by_axes([800])
    return f
for n in L:
    cm=TTFont('/home/claude/c/f/'+F[n]).getBestCmap();print(n,'없는 글자',{c for k in R for s in R[k][n] for c in s if ord(c) not in cm})
    c=collections.Counter(R[k][n] for k in R);print(' 겹침',[k for k,v in c.items() if v>1])
    f=font(n,100);z=[(min(78,590/f.getlength(R[k][n][0])*100),min(96,560/f.getlength(R[k][n][1])*100),k) for k in R]
    print(' 가장 작은 첫 줄',sorted((round(a),k) for a,b,k in z)[:8],'둘째 줄',sorted((round(b),k) for a,b,k in z)[:8])
