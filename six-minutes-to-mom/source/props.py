import numpy as np, bpy, sys, json, os
sys.path.insert(0,'../src')
from sdf import *; from cast import root, S
import cast
def props():
    cl,gl,sk,ru=MATS['cloth'],MATS['gloss'],MATS['skin'],MATS['rubber']
    r=root('mug'); mesh('p_mug',Sub(U(cap((0,0,.02),(0,0,.15),.062,.07),tor((.085,0,.085),.045,.013,1),k=.015),cap((0,0,.09),(0,0,.3),.052,.06),.008),(-.1,-.1,-.06),(.17,.1,.2),70,paint('#F4F1EA',((0,-.07,.09),(.04,.03,.035),'#D8433B',1.2),(lambda p:(np.hypot(p[:,0],p[:,1])<.055)*(p[:,2]>.05)*1.,'#4A2A18')),gl,r)
    r=root('clock'); bd=U(box((0,0,.15),(.34,.10,.13),.045),box((0,0,.03),(.37,.125,.03),.02),k=.02); bd=Sub(Sub(bd,box((.165,-.11,.155),(.135,.03,.075),.015),.006),box((-.165,-.11,.155),(.135,.03,.075),.015),.006)
    mesh('p_clock',bd,(-.42,-.16,-.02),(.42,.16,.32),130,paint('#9A5A2C',(lambda p:S(.07,.05,p[:,2]),'#6B3A1C'),((0,-.1,.27),(.3,.05,.03),'#C98345',.6)),gl,r)
    for s,c in ((-1,'#2FB596'),(1,'#DB7750')): mesh('p_btn'+('L' if s<0 else 'R'),cap((s*.17,0,.27),(s*.17,0,.335),.055),(s*.17-.08,-.08,.2),(s*.17+.08,.08,.41),40,c,gl,r)
    r=root('stand'); mesh('p_stand',U(box((0,0,.72),(.44,.24,.03),.025),cap((0,0,.10),(0,0,.68),.045,.05),ell((0,0,.36),(.085,.085,.09)),box((0,0,.035),(.22,.18,.035),.03),k=.05),(-.5,-.3,-.02),(.5,.3,.8),90,paint('#F4EAD5',((0,0,.36),(.2,.2,.05),'#F2B134',.9)),gl,r)
    r=root('easel'); leg=lambda a,b:cap(a,b,.026); mesh('p_easel',U(leg((-.42,-.02,0),(-.10,.07,1.85)),leg((.42,-.02,0),(.10,.07,1.85)),leg((0,.55,0),(0,.09,1.75)),cap((-.50,-.05,.60),(.50,-.05,.60),.032),cap((-.2,.05,1.55),(.2,.05,1.55),.022),k=.01),(-.6,-.12,-.03),(.6,.62,1.92),110,'#C98B55',gl,r)
    mesh('p_canvas',box((0,-.05,1.14),(.43,.022,.52),.01),(-.48,-.1,.58),(.48,0,1.7),80,'#FBF7EC',cl,r)
    r=root('palette'); mesh('p_palette',Sub(ell((0,0,0),(.19,.14,.014)),cap((.09,-.05,-.1),(.09,-.05,.1),.026),.004),(-.22,-.17,-.03),(.22,.17,.04),90,paint('#C98B55',*[((.13*np.cos(a),.09*np.sin(a),.012),(.03,.03,.03),c,1.4) for a,c in zip(np.arange(.9,5.6,.8),('#E4572E','#F2B134','#2F7FB5','#8E3FA6','#3F9B57','#FFFFFF'))]),gl,r)
    r=root('brush'); mesh('p_brush',U(cap((0,0,-.16),(0,0,.10),.010,.013),cap((0,0,.10),(0,0,.20),.022,.006),k=.006),(-.04,-.04,-.18),(.04,.04,.22),70,paint('#8A4B23',(lambda p:S(.085,.09,p[:,2]),'#D0D0D0'),(lambda p:S(.12,.125,p[:,2]),'#E4572E')),gl,r)
    r=root('stack'); rg=np.random.default_rng(1); o=mesh('p_stack',box((0,0,.60),(.30,.23,.60),.015),(-.36,-.3,-.02),(.36,.3,1.24),120,lambda p:lin('#FFFDF5')*(.80+.2*np.abs(np.sin(p[:,2]*310))[:,None]),cl,r,lambda p:.012*np.sin(p[...,2]*23+1)*np.sign(p[...,0])+.006*np.sin(p[...,2]*71))
    r=root('phone'); mesh('p_phone',U(chain([(0,-.02,-.10),(0,.03,-.05),(0,.03,.05),(0,-.02,.10)],[.034,.026,.026,.034]),ell((0,-.035,-.11),(.042,.03,.042)),ell((0,-.035,.11),(.042,.03,.042)),k=.03),(-.07,-.09,-.17),(.07,.08,.17),60,'#D8433B',gl,r)
    r=root('bowl'); mesh('p_bowl',Sub(Sub(ell((0,0,.20),(.27,.27,.21)),half(2,.21,1) if 0 else (lambda p:.215-p[...,2]),.008),ell((0,0,.23),(.24,.24,.19)),.008),(-.3,-.3,-.03),(.3,.3,.27),100,paint('#5B8DEF',(lambda p:S(.16,.165,p[:,2])*S(.19,.185,p[:,2]),'#FFFFFF')),gl,r); mesh('p_batter',ell((0,0,.13),(.215,.215,.05)),(-.25,-.25,.05),(.25,.25,.2),50,'#FFD6DE',gl,r,lambda p:.012*np.sin(p[...,0]*40)*np.cos(p[...,1]*40))
    r=root('bag'); mesh('p_bag',U(box((0,0,.17),(.13,.085,.17),.03),box((0,0,.36),(.115,.02,.045),.015),k=.06),(-.18,-.13,-.02),(.18,.13,.43),70,paint('#9AA0A8',(lambda p:S(.06,.065,p[:,2])*S(.27,.265,p[:,2])*(p[:,1]<-.05),'#F4F1EA')),cl,r,lambda p:.006*np.sin(p[...,0]*50+p[...,2]*30))
    # the cake
    r=root('cake'); T1=box((0,0,.14),(.34,.34,.14),.05); cyl=lambda z0,z1,R,rr:(lambda p:(lambda a,b:np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-rr)(np.hypot(p[...,0],p[...,1])-R+rr,np.abs(p[...,2]-(z0+z1)/2)-(z1-z0)/2+rr))
    dr=[cap((R*np.cos(a),R*np.sin(a),z),(R*np.cos(a),R*np.sin(a),z-l),.028,.024) for R,z,n in ((.345,.26,17),(.225,.50,12)) for i in range(n) for a,l in [(i*6.283/n,.05+.06*abs(np.sin(i*2.3)))]]
    do=[cap((R*np.cos(a),R*np.sin(a),z),(R*np.cos(a),R*np.sin(a),z+.045),.034,.006) for R,z,n in ((.30,.285,20),(.18,.525,12)) for a in np.arange(n)*6.283/n]
    sb=[(0,0,.56,.07)]+[(.12*np.cos(a),.12*np.sin(a),.545,.042) for a in np.arange(5)*1.2566]; be=[cap((x,y,z+R*.25),(x,y,z-R*.35),R*.72,R*.3) if 0 else cap((x,y,z),(x,y,z+R*1.05),R,R*.35) for x,y,z,R in sb]
    def cc(p):
        R=np.hypot(p[:,0],p[:,1]); C=np.tile(lin('#F6C78E'),(len(p),1)); d=U(*dr,cyl(.235,.285,.350,.02),cyl(.475,.525,.230,.02),k=.02)(p); w=S(.012,.004,d)[:,None]; C=C*(1-w)+lin('#FF9EBB')*w; w=S(.012,.004,np.min([f(p) for f in do],0))[:,None]; C=C*(1-w)+lin('#FFFDF6')*w; w=S(.01,.002,np.min([f(p) for f in be],0))[:,None]; sd=(np.sin(p[:,0]*190)*np.sin(p[:,1]*190)*np.sin(p[:,2]*190)>.45)[:,None]; C=C*(1-w)+np.where(sd,lin('#FFE08A'),lin('#E3263A'))*w; g=(np.sin(p[:,0]*61+p[:,2]*47)*np.sin(p[:,1]*57-p[:,2]*39)>.72)*(d>.02)*1.; return C*(1-g[:,None]*.8)+lin('#7C828C')*g[:,None]*.8
    mesh('p_cake',U(cyl(.0,.27,.335,.03),cyl(.24,.51,.215,.03),cyl(.235,.285,.350,.02),cyl(.475,.525,.230,.02),*dr,*do,*be,k=.012),(-.42,-.42,-.02),(.42,.42,.66),150,cc,mat('icing',.35,.2,.25),r); mesh('p_plate',U(ell((0,0,-.02),(.44,.44,.022)),cap((0,0,-.10),(0,0,-.02),.07,.04),ell((0,0,-.105),(.16,.16,.018)),k=.03),(-.5,-.5,-.14),(.5,.5,.03),90,'#FFFFFF',gl,r)
    # the toaster
    r=root('toaster'); mesh('p_toaster',Sub(Sub(U(box((0,0,.17),(.23,.13,.14),.07),box((0,0,.02),(.24,.14,.02),.015),k=.02),box((0,-.045,.32),(.17,.02,.08),.008),.006),box((0,.045,.32),(.17,.02,.08),.008),.006),(-.29,-.18,-.02),(.29,.18,.34),120,paint('#D5DAE0',(lambda p:S(.045,.04,p[:,2]),'#2C2F36'),(lambda p:((np.abs(p[:,2]-.17)<.012)*(p[:,1]<-.1))*1.,'#D8433B')),mat('chrome',.16,0,.5,.75),r)
    mesh('p_lever',box((.255,0,.22),(.03,.035,.014),.01),(.2,-.06,.18),(.3,.06,.26),30,'#2C2F36',gl,r)
    r=root('toast'); mesh('p_toast',U(box((0,0,0),(.125,.018,.11),.014),ell((.06,0,.10),(.075,.018,.05)),ell((-.06,0,.10),(.075,.018,.05)),k=.02),(-.17,-.04,-.13),(.17,.04,.18),70,paint('#A8652C',(lambda p:S(.02,.0,U(box((0,0,0),(.105,.05,.09),.014),ell((.055,0,.09),(.06,.05,.04)),ell((-.055,0,.09),(.06,.05,.04)),k=.02)(p)),'#F2C77E')),cl,r)
    r=root('crate'); bxx=Sub(box((0,0,.32),(.42,.32,.32),.012),box((0,0,.5),(.395,.295,.48),.005),.004); mesh('p_crate',bxx,(-.46,-.36,-.02),(.46,.36,.68),120,paint('#C9975B',(lambda p:S(.06,.055,np.abs(p[:,0]))*(p[:,2]<.62)*(np.abs(p[:,1])>.3),'#E8D3A8')),cl,r); fl=lambda s:cap((s*.42,0,.64),(s*.60,0,.56),.01)
    for s in (-1,1): o=mesh('p_flap%d'%s,box((s*.52,0,.60),(.11,.31,.008),.004),(s*.52-.15,-.34,.57),(s*.52+.15,.34,.63),70,'#D8A868',cl,r)
    r=root('moustache'); mesh('p_moustache',U(*[chain([(0,0,0),(s*.05,-.012,.012),(s*.10,-.004,-.006),(s*.15,.012,.03),(s*.155,.014,.055)],[.018,.027,.022,.010,.004]) for s in (1,-1)],k=.01),(-.2,-.06,-.05),(.2,.05,.09),90,'#1E1620',ru,r)
    rg=np.random.default_rng(6); r=root('splat'); P=[ell((0,0,0),(.13,.13,.045))]
    for a in np.arange(0,6.28,.52): L=rg.uniform(.10,.26); P.append(cap((0,0,0),(L*np.cos(a),L*np.sin(a),0),.045,.014)); P.append(ell((L*1.08*np.cos(a),L*1.08*np.sin(a),0),(rg.uniform(.02,.04),)*2+(.018,)))
    mesh('p_splat',And(U(*P,k=.05),half(2,-.004,-1),.006),(-.36,-.36,-.02),(.36,.36,.07),100,paint('#FF9EBB',((.05,.03,.02),(.07,.07,.07),'#FFFDF6',.9),((-.1,-.06,.02),(.04,.04,.07),'#F6C78E',.9)),MATS['icing'],r)
    r=root('scroll'); mesh('p_rod',U(cap((-.27,0,0),(.27,0,0),.022),ell((-.29,0,0),(.03,.03,.03)),ell((.29,0,0),(.03,.03,.03)),k=.01),(-.34,-.05,-.05),(.34,.05,.05),80,'#9A5A2C',gl,r)
    r=root('lid'); mesh('p_lampshade',Sub(cap((0,0,0),(0,0,.28),.30,.17),cap((0,0,-.05),(0,0,.26),.285,.155),.005),(-.34,-.34,-.0),(.34,.34,.5),80,'#F2B134',cl,r)
def hammer():
    import film; from mathutils import Matrix
    ro,parts=film.hammer(); cols=dict(Grip='#5A3320',Cord='#3A2014',Cap='#8A8F98',Collar='#9EA4AE',Pommel='#9EA4AE',Spiral='#B9BEC6',Strap='#6B3E26'); o=root('hammer'); ro.parent=o; zs=[(q.matrix_world@__import__('mathutils').Vector(c)).z for q in parts for c in q.bound_box]; 
    for q in parts:
        n=q.name[2:].split('.')[0]; q.data.materials.clear(); q.data.materials.append(mat('steel_'+n,.32 if n not in('Grip','Cord','Strap') else .7,0,0,.85 if n not in('Grip','Cord','Strap') else 0,cols.get(n,'#A4AAB4' if n=='Head' else '#6E747E'))); q.data.polygons.foreach_set('use_smooth',np.zeros(len(q.data.polygons),bool) if n=='Head' else np.ones(len(q.data.polygons),bool))
    print('hammer z',min(zs),max(zs)); return ro
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); HF=cast.build(); props(); json.dump(HF,open('web/face.json','w')); hammer(); keep={'hand':.35}; tot=0
    for o in bpy.data.objects:
        if o.type!='MESH' or o.name.startswith('H_'): continue
        n=len(o.data.polygons); tgt=14000 if n>60000 else 8000 if n>20000 else 5000; 
        if o.name in('claude_vest','mom_flowers','p_cake','jo_hair','mom_hair'): tgt=26000
        if n>tgt: d=o.modifiers.new('d','DECIMATE'); d.ratio=tgt/n
        tot+=min(n,tgt)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('out/cast.blend')); bpy.ops.export_scene.gltf(filepath='web/cast.glb',export_apply=True,export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_normals=True,export_materials='EXPORT'); print('tris',tot,os.path.getsize('web/cast.glb')/1e6)
