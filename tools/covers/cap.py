import sys,numpy as np
from PIL import Image
w=sys.argv.pop(1);sys.argv=['x']
O='/home/claude/c/r/'
if w=='astro':
    import astro as A;A.text=lambda c,t:None;A.mark=(lambda m:lambda:(__import__('cairocffi').ImageSurface(0,1080,1920),None))(0)
    try:A.sims()
    except Exception as e:print(e)
    for t in(2.05,8.3,1.2):Image.fromarray(np.asarray(A.raw(t)).reshape(1920,1080,4)[...,2::-1].copy()).save(O+f'astro{t}.png')
if w=='heo':
    import heo as A;A.text=lambda *a,**k:0;A.ink=lambda *a:None
    for t in(11.1,6.0):s=A.draw(t);s.flush();Image.fromarray(np.frombuffer(bytes(s.get_data()),np.uint8).reshape(1920,1080,4)[...,2::-1].copy()).save(O+f'heo{t}.png')
if w=='flock':
    import clean_flock as A;A.age=lambda *a:None
    for t in(1.0,2.4,3.3,4.6):A.img(t).save(O+f'flock{t}.png')
