import bpy,sys
for o in bpy.data.objects:
    m=[x.type+':'+(x.object.name if getattr(x,'object',None) else '') for x in o.modifiers]
    print('OBJ',o.type,o.name,'verts',len(o.data.vertices) if o.type=='MESH' else '','parent',o.parent.name if o.parent else None,m[:4],'mats',[s.material.name for s in o.material_slots if s.material][:4],tuple(round(v,2) for v in o.dimensions))
for a in bpy.data.objects:
    if a.type=='ARMATURE': print('ARM',a.name,len(a.data.bones),[b.name for b in a.data.bones if 'ight' in b.name or b.name.endswith('.R') or '_r' in b.name][:40], a.animation_data.action.name if a.animation_data and a.animation_data.action else None)
