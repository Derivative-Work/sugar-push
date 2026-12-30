import bpy, numpy as np, sys
for n in ("Human.154","Human.163"):
    o=bpy.data.objects[n]; me=o.data; a=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",a); a=a.reshape(-1,3)
    print("REST",n,len(a),"co",a.min(0).round(3),a.max(0).round(3),"mw",[round(x,3) for x in o.matrix_world.translation],"keys",[(k.name,round(k.value,2)) for k in me.shape_keys.key_blocks] if me.shape_keys else None,"mods",[(m.type,m.name,m.show_render) for m in o.modifiers])
    rig=next(m.object for m in o.modifiers if m.type=="ARMATURE"); print("  rig",rig.name,"pose_position",rig.data.pose_position,"mw",[[round(v,3) for v in r] for r in rig.matrix_world])
