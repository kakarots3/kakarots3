import sys,pickle,numpy as np
from PIL import Image,ImageDraw
o=pickle.load(open(sys.argv[1],'rb')); names=sys.argv[2].split(','); k=int(sys.argv[4]) if len(sys.argv)>4 else 8
CW,CH=330,280; im=Image.new('RGBA',(CW*k,CH*len(names)),(96,104,116,255)); d=ImageDraw.Draw(im)
for j,n in enumerate(names):
    fr=o[n]['frames']; ix=np.linspace(0,len(fr)-1,k).round().astype(int)
    for i,q in enumerate(ix):
        a=Image.fromarray(fr[q][0]).crop((110,150,110+CW,150+CH)); im.alpha_composite(a,(i*CW,j*CH)); d.text((i*CW+4,j*CH+4),f'{n} {q*o[n]["step"]}',fill='white')
im.save(sys.argv[3])
