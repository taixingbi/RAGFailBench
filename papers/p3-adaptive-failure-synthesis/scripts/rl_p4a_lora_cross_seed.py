"""Paper 3 / RL-P4a: cross-seed similarity of the LoRA updates (DeltaW = scale * B A), reporting only.
usage: python -I scripts/rl_p4a_lora_cross_seed.py <dir with s{seed}_ck{step}.safetensors>  > reports/rl_p4a/lora_cross_seed.json
"""
import json,math,struct,sys
import numpy as np
L=sys.argv[1]
def load_st(p):
    b=open(p,'rb').read(); n=struct.unpack("<Q",b[:8])[0]; h=json.loads(b[8:8+n]); out={}
    for k,v in h.items():
        if k=="__metadata__": continue
        s,e=v["data_offsets"]; raw=b[8+n+s:8+n+e]
        a={"F32":lambda:np.frombuffer(raw,np.float32),"BF16":lambda:(np.frombuffer(raw,np.uint16).astype(np.uint32)<<16).view(np.float32)}[v["dtype"]]()
        out[k]=a.reshape(v["shape"]).astype(np.float64)
    return out
def ip(t1,t2):
    tot=0
    for k in t1:
        if "lora_A" not in k: continue
        A1,B1,A2,B2=t1[k],t1[k.replace("lora_A","lora_B")],t2[k],t2[k.replace("lora_A","lora_B")]
        tot+=float(np.trace((A1@A2.T)@(B2.T@B1)))*4
    return tot
res={}
for T in (100,200):
    W={s:load_st(f"{L}/s{s}_ck{T}.safetensors") for s in (11,22,33)}
    n={s:ip(W[s],W[s]) for s in W}
    for a,b in ((11,22),(11,33),(22,33)):
        x=ip(W[a],W[b]); res[f"step{T} s{a}-s{b}"]={"cosine":round(x/math.sqrt(n[a]*n[b]),4),"distance":round(math.sqrt(n[a]+n[b]-2*x),4)}
print(json.dumps(res,indent=1))
