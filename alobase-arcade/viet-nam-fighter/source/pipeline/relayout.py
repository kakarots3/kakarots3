# re-pack every atlas 4096 wide so its height stays under phone GPU texture limits
import json,numpy as np,os
from PIL import Image
from pack4 import pack
from multiprocessing import Pool
Image.MAX_IMAGE_PIXELS=None
def one(n):
    m=json.load(open(f'A_{n}.json'));im=np.asarray(Image.open(f'A_{n}.webp').convert('RGBA'));L=[f for a in m.values() for f in a['f']]
    items=[im[f[1]:f[1]+f[3],f[0]:f[0]+f[2]] for f in L];o,pos=pack(items,4096)
    for i,f in enumerate(L): f[0],f[1]=map(int,pos[i])
    Image.fromarray(o).save(f'wide/A_{n}.webp',lossless=True,quality=100,method=6);json.dump(m,open(f'wide/A_{n}.json','w'),separators=(',',':'));return n,o.shape,os.path.getsize(f'wide/A_{n}.webp')//1024
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap_unordered(one,['son','thuy','giong','quy','sanh','ho','chan','set']): print(*r,flush=True)
