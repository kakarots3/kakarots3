# MakeHuman CC0 base mesh -> numpy (vertices, faces by group, joints, weights)
import json,os,math
import numpy as np
D=os.path.expanduser('ref/makehuman/makehuman/data/')
def base():
    V=[];F={};g=None
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '): F.setdefault(g,[]).append([int(x.split('/')[0])-1 for x in l.split()[1:]])
    return np.array(V),F
def target(V,path,w):
    if not path.endswith('.target'): path+='.target'
    for l in open(D+'targets/'+path):
        if l[0]=='#': continue
        a=l.split()
        if len(a)==4: V[int(a[0])]+=w*np.array([float(x) for x in a[1:]])
def rig(V,F):
    s=json.load(open(D+'rigs/default.mhskel'))
    J={k:V[v].mean(0) for k,v in s['joints'].items()}
    B={k:(J[b['head']],J[b['tail']],b['parent']) for k,b in s['bones'].items()}
    W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
    return B,W
