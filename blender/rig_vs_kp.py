# Lead agent's check (decisions 135): the built, keyed rig against the recorded joints: every dancer's shoulders, elbows, wrists, every 4th frame of a class span.
# Usage: GRIP_JSON=<json> blender -b --factory-startup -t 3 --python blender/rig_vs_kp.py -- <span>
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(os.path.dirname(HERE))
span=sys.argv[sys.argv.index('--')+1]
import bpy,numpy as np
import dance as DA,dance_body as DB,dance_steps as DS
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30
DA.stage(DS.load_json('config/world.json')); cfg=DA.cfg_load()
fl=DA.add_dancers(span=tuple(cfg['spans'][span]),into_current=True,checks=False,contacts=False)['floor']
BN={2:'RightArm',3:'RightForeArm',4:'RightHand',5:'LeftArm',6:'LeftForeArm',7:'LeftHand'}; out={}
for i,f in enumerate(fl.frames):
    if i%4: continue
    sc.frame_set(f)
    for n,d in fl.dancers.items():
        rig=d.body.rig; ev=rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
        for j,b in BN.items():
            pb=ev.pose.bones.get(DB.P+b); w=ev.matrix_world@pb.head
            e=100*float(np.linalg.norm(np.array(w)-np.asarray(fl.kp[n][i][j],float)))
            o=out.setdefault((n,b),[0,0,None,None]); 
            if e>2: o[1]+=1; o[2]=o[2] or f; o[3]=f
            if e>o[0]: o[0]=e; o.append(f) if len(o)<5 else o.__setitem__(4,f)
for k,o in sorted(out.items(),key=lambda x:-x[1][0])[:14]: print('RIGKP',span,k,'max %.1f cm at %s, sampled frames over 2 cm: %d (%s-%s)'%(o[0],o[4] if len(o)>4 else None,o[1],o[2],o[3]),flush=True)
