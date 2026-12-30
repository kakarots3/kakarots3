# Builds the two fighter bodies (rest pose, Z up, facing +X, right side toward -Y camera?) from CC0 MakeHuman mesh
import numpy as np, mh
def norm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-9)
# simplified bones: name -> (mh head bone, mh tail bone end, source bones)
GROUP={}
for s in 'LR':
    GROUP[f'uarm1.{s}']=[f'upperarm01.{s}']; GROUP[f'uarm2.{s}']=[f'upperarm02.{s}']
    GROUP[f'farm1.{s}']=[f'lowerarm01.{s}']; GROUP[f'farm2.{s}']=[f'lowerarm02.{s}']
    GROUP[f'hand.{s}']=[f'wrist.{s}']+[f'metacarpal{i}.{s}' for i in range(1,5)]
    for f in range(1,6):
        for j in range(1,4): GROUP[f'fin{f}{j}.{s}']=[f'finger{f}-{j}.{s}']
    GROUP[f'clav.{s}']=[f'clavicle.{s}',f'shoulder01.{s}']
    GROUP[f'thigh1.{s}']=[f'upperleg01.{s}']; GROUP[f'thigh2.{s}']=[f'upperleg02.{s}']
    GROUP[f'shin.{s}']=[f'lowerleg01.{s}',f'lowerleg02.{s}']
    GROUP[f'foot.{s}']=[f'foot.{s}']; GROUP[f'toe.{s}']=[f'toe{i}-{j}.{s}' for i in range(1,6) for j in range(1,4)]
GROUP['pelvis']=['root','pelvis.L','pelvis.R']
GROUP['waist']=['spine05','spine04']; GROUP['belly']=['spine03']; GROUP['chest']=['spine02','spine01','breast.L','breast.R']
GROUP['neck']=['neck01','neck02']; 
def build(mods):
    V,F=mh.base()
    for p,w in mods: mh.target(V,p,w)
    B,W=mh.rig(V,F)
    BN=list(GROUP)+['head']; idx={b:i for i,b in enumerate(BN)}; s2g={s:g for g,l in GROUP.items() for s in l}
    M=np.zeros((len(V),len(BN)),np.float32)
    for b,l in W.items():
        g=idx[s2g.get(b,'head')]
        for i,w in l: M[i,g]+=w
    s=M.sum(1,keepdims=True); 
    # helper verts lacking weights: nearest body vert
    bad=np.where(s[:,0]<1e-4)[0]
    if len(bad):
        good=np.where(s[:,0]>1e-4)[0]
        for i in bad: M[i]=M[good[np.argmin(((V[good]-V[i])**2).sum(1))]]
        s=M.sum(1,keepdims=True)
    M/=s
    # convert to: x forward, y left, z up; unit = metres-ish (dm -> m)
    C=lambda a: np.stack([a[...,2],a[...,0],a[...,1]],-1)*0.1
    V=C(V); J={k:(C(h),C(t)) for k,(h,t,p) in B.items()}
    body=np.unique(np.array(F['body']).ravel()); z0=V[body,2].min(); V[:,2]-=z0
    for k in J: J[k]=(J[k][0]-[0,0,z0],J[k][1]-[0,0,z0])
    return V,F,M,BN,J
