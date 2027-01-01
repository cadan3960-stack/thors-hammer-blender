import numpy as np, bpy, math, sys, json, os
from mathutils import Vector
from sdf import *
M={}
def pm(h,r=.6,metal=0,coat=0,emit=0):
    k=(h,r,metal,coat,emit)
    if k not in M: M[k]=mat('p%d'%len(M),r,0,coat,metal,h,emit)
    return M[k]
def add(o,m,bev=0,sm=False):
    o.data.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; sm=True
    if sm: o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
    if bev: o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def bx(c,s,h,bev=.02,r=.6,**k): bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False); return add(o,pm(h,r,**k),bev)
def cy(c,R,H,h,bev=.01,r=.5,rot=(0,0,0),R2=None,**k):
    if R2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=R,depth=H,location=c,rotation=rot,vertices=48)
    else: bpy.ops.mesh.primitive_cone_add(radius1=R,radius2=R2,depth=H,location=c,rotation=rot,vertices=48)
    return add(bpy.context.object,pm(h,r,**k),bev)
def sp(c,R,h,sc=(1,1,1),r=.5,**k): bpy.ops.mesh.primitive_uv_sphere_add(radius=R,location=c,segments=32,ring_count=18); o=bpy.context.object; o.scale=sc; return add(o,pm(h,r,**k),0,True)
def tex(name,kind,sc,a,b,rough,**k):
    m=mat(name,rough,0,k.get('coat',0),0,a); n=m.node_tree; N=n.nodes; p=N['Principled BSDF']; c=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; mp.inputs['Rotation'].default_value=k.get('rot',(0,0,0)); n.links.new(c.outputs['Position'],mp.inputs[0])
    if kind=='brick':
        t=N.new('ShaderNodeTexBrick'); t.inputs['Color1'].default_value=(*lin(a),1); t.inputs['Color2'].default_value=(*lin(b),1); t.inputs['Mortar'].default_value=(*lin(k['m']),1); t.inputs['Mortar Size'].default_value=k.get('ms',.008); t.inputs['Scale'].default_value=1; t.inputs['Brick Width'].default_value=k.get('bw',1.6); t.inputs['Row Height'].default_value=k.get('rh',.16); n.links.new(mp.outputs[0],t.inputs[0]); n.links.new(t.outputs[0],p.inputs['Base Color'])
        if k.get('grain'): g=N.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=3; g.inputs['Detail'].default_value=6; q=N.new('ShaderNodeMapping'); q.inputs['Scale'].default_value=(.6,9,1); n.links.new(c.outputs['Position'],q.inputs[0]); n.links.new(q.outputs[0],g.inputs[0]); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=.45; n.links.new(t.outputs[0],x.inputs[6]); n.links.new(g.outputs[1],x.inputs[7]); n.links.new(x.outputs[2],p.inputs['Base Color'])
    else:
        s=N.new('ShaderNodeSeparateXYZ'); n.links.new(mp.outputs[0],s.inputs[0]); w=N.new('ShaderNodeMath'); w.operation='SINE'; n.links.new(s.outputs[0],w.inputs[0]); g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.0; n.links.new(w.outputs[0],g.inputs[0]); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*lin(a),1); x.inputs[7].default_value=(*lin(b),1); n.links.new(g.outputs[0],x.inputs[0]); n.links.new(x.outputs[2],p.inputs['Base Color'])
    return m
def plane(v,m): me=bpy.data.meshes.new('pl'); me.from_pydata(v,[],[(0,1,2,3)]); o=bpy.data.objects.new('pl',me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o
def plant(x,y,z,s,pot='#E2673F'):
    cy((x,y,z+.11*s),.10*s,.22*s,pot,.01,R2=.14*s); rg=np.random.default_rng(int(abs(x*10))); G=[]
    for i in range(11): a=i*2.4; h=rg.uniform(.25,.55)*s; w=rg.uniform(.10,.24)*s; G.append(chain([(0,0,.18*s),(w*.5*np.cos(a),w*.5*np.sin(a),.18*s+h*.7),(w*np.cos(a),w*np.sin(a),.18*s+h)],[.012*s,.05*s,.008*s]))
    o=mesh('leaf',U(*G,k=.01),(-.35*s,-.35*s,.1*s),(.35*s,.35*s,.85*s),70,paint('#3F9B57',((0,0,.75*s),(.4*s,.4*s,.25*s),'#8FD06B',.8)),mat('leaf',.5,.2)); o.location=(x,y,z)
def room():
    fl=tex('floor','brick',(1,1,1),'#C98B55','#B87743',.38,m='#7A4A28',grain=1,coat=.15); plane([(-6.5,-7,0),(7.6,-7,0),(7.6,3,0),(-6.5,3,0)],fl)
    wp=tex('wallp','stripe',(13,1,1),'#F7DC9C','#F3CF82',.8); plane([(-6.5,3,0),(7.6,3,0),(7.6,3,4.3),(-6.5,3,4.3)],wp); sw=pm('#F3CF82',.8); plane([(-6.5,-7,0),(-6.5,3,0),(-6.5,3,4.3),(-6.5,-7,4.3)],sw); plane([(7.6,3,0),(7.6,-7,0),(7.6,-7,4.3),(7.6,3,4.3)],sw); plane([(-6.5,-7,4.3),(7.6,-7,4.3),(7.6,3,4.3),(-6.5,3,4.3)],pm('#FFF6E4',.9))
    bx((.2,2.97,.45),(13.6,.05,.9),'#FDF8EC',.01); bx((.2,2.94,.93),(13.6,.09,.07),'#FFFFFF',.015); bx((.2,2.93,.09),(13.6,.1,.18),'#FFFFFF',.015); bx((.2,2.93,4.2),(13.6,.14,.16),'#FFFFFF',.02)
    for x in np.arange(-6.2,7.3,.75): bx((x,2.945,.5),(.05,.04,.68),'#FFFFFF',.008)
    # window
    wx=-2.0; plane([(wx-.95,2.985,1.45),(wx+.95,2.985,1.45),(wx+.95,2.985,3.25),(wx-.95,2.985,3.25)],mat('skyw',1,0,0,0,'#9FD8F7',2.1))
    for x,z,R in ((-2.6,1.5,.42),(-2.1,1.42,.5),(-1.5,1.5,.45)): sp((x,2.97,z),R,'#6DBB5A',(1,.02,1),emit=.5)
    for x,z,R in ((-2.4,2.85,.15),(-2.25,2.9,.2),(-2.02,2.85,.14)): sp((x,2.97,z),R,'#FFFFFF',(1.2,.02,.8),emit=1.6)
    for a in (-1,0,1): bx((wx+a*.95,2.93,2.35),(.08,.12,1.9),'#FFFFFF',.015)
    for z in (1.42,2.35,3.28): bx((wx,2.93,z),(2.0,.12,.08),'#FFFFFF',.015)
    bx((wx,2.86,1.37),(2.3,.3,.06),'#FFFFFF',.02); cy((wx,2.78,3.5),.025,2.9,'#B9793F',0,rot=(0,math.pi/2,0))
    for s in (-1,1):
        cf=lambda p,s=s:np.maximum(np.abs(p[...,1]-.05*np.sin(p[...,0]*34)*(.5+.5*S_(2.2,1.0,p[...,2]+0)))-.02,np.maximum(np.abs(p[...,0])-(.28-.10*np.exp(-((p[...,2]-1.0)/.35)**2)),np.abs(p[...,2]-1.25)-1.2)); o=mesh('curt',cf,(-.4,-.14,0),(.4,.14,2.5),150,'#E4572E',mat('curt',.9,.6)); o.location=(wx+s*1.12,2.78,1.0)
    plant(-2.55,2.8,1.4,.55); cy((-1.5,2.82,1.5),.06,.2,'#5B8DEF',.01)
    # door
    bx((-4.5,2.94,1.35),(1.45,.12,2.75),'#FFFFFF',.02); bx((-4.5,2.90,1.32),(1.2,.1,2.6),'#D8433B',.02,.35,coat=.3)
    for z,h in ((.72,.9),(1.9,1.05)):
        for x in (-4.78,-4.22): bx((x,2.845,z),(.4,.04,h),'#E5564D',.03,.35,coat=.3)
    sp((-4.02,2.79,1.25),.05,'#F0C04A',r=.2,metal=1); bx((-4.5,2.2,.015),(1.3,.75,.03),'#7C9A5E',.01,.95)
    # sofa
    sf=U(box((0,.28,.62),(1.02,.17,.42),.14),box((0,-.02,.33),(1.02,.42,.15),.1),box((1.02,-.02,.47),(.15,.45,.30),.13),box((-1.02,-.02,.47),(.15,.45,.30),.13),k=.05); o=mesh('sofa',sf,(-1.3,-.55,.1),(1.3,.55,1.15),120,'#3D7F8C',mat('sofa',.9,.7)); o.location=(-2.35,2.15,0); o=mesh('cush',U(box((.48,-.1,.53),(.46,.36,.10),.09),box((-.48,-.1,.53),(.46,.36,.10),.09),k=.01),(-1.05,-.52,.38),(1.05,.34,.7),110,'#4A95A3',MATS['sofa']); o.location=(-2.35,2.15,0)
    for x,c,a in ((-2.95,'#F2B134',.3),(-1.72,'#E4572E',-.35)): o=mesh('pil',box((0,0,0),(.22,.09,.22),.085),(-.3,-.14,-.3),(.3,.14,.3),60,c,mat('pil',.9,.6)); o.location=(x,2.14,.88); o.rotation_euler=(-.3,a,0)
    for x in (-3.3,-1.4):
        for y in (1.85,2.45): cy((x,y,.09),.035,.18,'#7A4A28')
    # pictures
    for x,z,w,h,c,d in ((-3.45,2.55,.42,.52,'#5B8DEF','#FFE08A'),(-.55,2.95,.34,.34,'#8FD0B4','#E4572E')): bx((x,2.95,z),(w+.1,.05,h+.1),'#7A4A28',.012); bx((x,2.92,z),(w,.02,h),c,.003); sp((x,2.91,z),.1,d,(1,.05,1))
    # wall clock & shelf
    cy((2.15,2.94,3.15),.26,.07,'#2C3E66',.02,rot=(math.pi/2,0,0)); cy((2.15,2.895,3.15),.22,.02,'#FFFDF5',.004,rot=(math.pi/2,0,0)); bx((2.15,2.88,3.22),(.02,.01,.15),'#222222',0); bx((2.2,2.88,3.13),(.11,.01,.02),'#222222',0)
    bx((2.15,2.80,2.2),(1.15,.34,.05),'#A8683A',.012); bx((2.15,2.80,1.65),(1.15,.34,.05),'#A8683A',.012); rg=np.random.default_rng(1); x=1.66
    for i in range(12): w=rg.uniform(.045,.08); h=rg.uniform(.24,.36); bx((x+w/2,2.82,2.225+h/2),(w,.22,h),['#D8433B','#2F7F8C','#F2B134','#4F5D9C','#7FA35A','#F4EAD5'][rg.integers(6)],.006); x+=w+.004
    plant(2.52,2.8,2.22,.62,'#F4EAD5')
    for x,c in ((1.75,'#E9C46A'),(1.97,'#E76F51'),(2.19,'#8AB17D')): cy((x,2.8,1.76),.075,.17,c,.012,.25,coat=.5); cy((x,2.8,1.86),.08,.03,'#A8683A',.008)
    cy((2.48,2.8,1.74),.10,.13,'#5B8DEF',.02,R2=.13)
    bx((1.35,2.72,.42),(.5,.4,.84),'#A8683A',.02); plant(1.35,2.72,.84,.95)
    # fridge
    o=mesh('fridge',Sub(box((0,0,1.16),(.46,.38,1.12),.13),box((0,-.4,1.62),(.6,.06,.008),.002),.01),(-.52,-.46,0),(.52,.42,2.32),120,'#8ED1C2',mat('enam',.2,0,.7)); o.location=(3.2,2.52,.03); cy((2.86,2.10,1.85),.018,.32,'#F0F0F0',0,metal=1,r=.2); cy((2.86,2.10,1.25),.018,.42,'#F0F0F0',0,metal=1,r=.2)
    for x,z,c in ((3.3,1.95,'#FFF3B0'),(3.45,1.3,'#FFFFFF'),(3.12,1.25,'#FFC9DE')): bx((x,2.128,z),(.17,.006,.2),c,0); sp((x,2.118,z+.08),.016,'#E4572E')
    # counter, stove, cupboards
    def cab(x,w):
        bx((x,2.62,.47),(w-.01,.68,.86),'#F7F1E3',.012,.4); bx((x,2.27,.40),(w-.08,.03,.62),'#FFFDF6',.018,.35); bx((x,2.27,.80),(w-.08,.03,.12),'#FFFDF6',.012,.35); cy((x,2.235,.80),.012,.14,'#D9A441',0,metal=1,r=.25,rot=(0,math.pi/2,0)); cy((x+w*.3,2.235,.55),.012,.14,'#D9A441',0,metal=1,r=.25)
    for x,w in ((3.95,.55),(5.72,.7),(6.42,.7),(7.1,.7)): cab(x,w)
    bx((5.65,2.60,.925),(3.95,.76,.06),'#C98B55',.015,.3,coat=.3); bx((4.78,2.55,.47),(1.08,.78,.94),'#E9E4D8',.02,.25,coat=.5); bx((4.78,2.155,.42),(.9,.03,.6),'#3B3F46',.03,.15,coat=1); bx((4.78,2.135,.42),(.66,.02,.36),'#FF9A3C',.03,.3,emit=1.1); cy((4.78,2.10,.77),.018,.8,'#D0D0D0',0,metal=1,r=.2,rot=(0,math.pi/2,0)); bx((4.78,2.55,.955),(1.08,.76,.03),'#2A2D33',.01,.15)
    for i in range(4): cy((4.42+i*.24,2.14,.875),.035,.04,'#D8433B',.006,rot=(math.pi/2,0,0))
    tl=tex('tile','brick',(1,1,1),'#FFFFFF','#EAF6F4',.15,m='#CFE0DC',bw=.22,rh=.11,ms=.006,rot=(math.pi/2,0,0),coat=.6); plane([(3.66,2.965,.95),(7.6,2.965,.95),(7.6,2.965,2.05),(3.66,2.965,2.05)],tl)
    bx((4.78,2.68,2.55),(1.0,.6,.22),'#D8433B',.03,.3,coat=.4); cy((4.78,2.72,3.3),.26,1.5,'#E5564D',.01,.3,R2=.2,coat=.4)
    for x in (3.97,5.75,6.5,7.2): bx((x,2.76,2.62),(.7 if x>4 else .6,.44,1.1),'#F7F1E3',.015,.4); bx((x,2.53,2.62),(.6 if x>4 else .5,.03,.98),'#FFFDF6',.02,.35); cy((x+.2,2.5,2.25),.012,.14,'#D9A441',0,metal=1,r=.25)
    o=mesh('kettle',U(ell((0,0,.13),(.17,.17,.13)),cap((.12,0,.15),(.25,0,.25),.035,.022),tor((0,0,.27),.10,.014,1),ell((0,0,.27),(.03,.03,.025)),k=.03),(-.25,-.2,0),(.3,.2,.42),60,'#2F7FB5',MATS['enam']); o.location=(4.52,2.58,.97)
    cy((5.05,2.55,1.05),.16,.16,'#C0C5CC',.01,.2,metal=1); cy((5.35,2.40,1.08),.014,.34,'#333333',0,rot=(0,math.pi/2,0)); bx((5.95,2.6,1.1),(.34,.22,.28),'#F2B134',.03,.4); 
    for i,c in enumerate(('#D8433B','#8AB17D','#F4EAD5')): cy((6.35+i*.19,2.72,1.06+.03*i),.07,.2+.06*i,c,.012,.25,coat=.5)
    plant(7.0,2.6,.955,.7)
    # island
    bx((4.9,1.02,.40),(3.0,.78,.80),'#3E6D9C',.02,.45); [bx((4.9+i*.98,.625,.42),(.88,.03,.62),'#4A7DB0',.025,.4) for i in (-1,0,1)]; bx((4.9,1.02,.845),(3.3,1.0,.07),'#F4EFE6',.02,.12,coat=.6)
    # rug & lamps
    for R,c,z in ((2.25,'#F4EAD5',.012),(2.05,'#D9593A',.016),(1.75,'#F4EAD5',.020),(1.6,'#2F7F8C',.024),(.9,'#F2B134',.028)): o=cy((.6,-.3,z/2),R,z,c,.004,.95); o.scale.y=.62
    for x in (.3,4.9): cy((x,.3 if x<1 else 1.0,3.85),.008,.9,'#222222',0); cy((x,.3 if x<1 else 1.0,3.38),.34,.26,'#D8433B' if x<1 else '#F2B134',.01,.4,R2=.07,coat=.3); sp((x,.3 if x<1 else 1.0,3.27),.09,'#FFF1C9',emit=6)
    cy((-5.6,2.3,.02),.22,.04,'#333333'); cy((-5.6,2.3,1.0),.02,2.0,'#333333',0); cy((-5.6,2.3,2.1),.30,.36,'#FFE8B8',.01,.8,R2=.19,emit=1.0)
S_=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
def area(p,t,e,s,c,sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=s; l.color=c
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
def lights():
    area((-3.5,-6,3.9),(.5,1,1),420,2.6,(1,.94,.86)); area((5,-5.5,3.8),(3.5,1.5,1),230,2.6,(.95,.96,1)); area((-2,2.6,2.4),(-1,-1,.3),90,1.7,(.85,.94,1)); area((.3,.3,3.2),(.3,.3,0),45,.5,(1,.85,.62)); area((4.9,.8,3.2),(4.9,.8,0),45,.5,(1,.85,.62))
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.95,.88,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
def setup(W,H,spp):
    sc=bpy.context.scene; r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.samples=spp; c.use_denoising=True; c.use_light_tree=False; c.max_bounces=5; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False; r.threads_mode='FIXED'; r.threads=1; r.resolution_x=W; r.resolution_y=H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='None'; r.use_persistent_data=True; return sc
if __name__=='__main__':
    w,n=int(sys.argv[1]),int(sys.argv[2]); W,H,spp=int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); out=sys.argv[6]; ids=sys.argv[7:]; os.makedirs(out,exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); room(); lights(); sc=setup(W,H,spp); C=json.load(open('cams.json')); cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; f=lambda p:Vector((p[0],-p[2],p[1]))
    J=(['PANO'] if not ids else [])+[k for k in C if not ids or k in ids]
    for k in J[w::n]:
        if k=='PANO':
            cd.type='PANO'; cd.panorama_type='EQUIRECTANGULAR'; co.location=f((.9,1.2,.8)); co.rotation_euler=(math.pi/2,0,0); sc.render.resolution_x,sc.render.resolution_y=768,384; sc.cycles.samples=64; sc.render.image_settings.file_format='HDR'; sc.render.filepath=f'{out}/pano.hdr'; bpy.ops.render.render(write_still=True); cd.type='PERSP'; sc.render.resolution_x,sc.render.resolution_y=W,H; sc.cycles.samples=spp; sc.render.image_settings.file_format='PNG'; continue
        p,q,v=C[k]; co.location=f(p); co.rotation_euler=(f(q)-f(p)).to_track_quat('-Z','Y').to_euler(); cd.sensor_fit='VERTICAL'; cd.angle=math.radians(v); sc.render.filepath=f'{out}/{k}.png'; bpy.ops.render.render(write_still=True); print('plate',k,flush=True)
