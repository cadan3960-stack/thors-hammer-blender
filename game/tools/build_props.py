"""Blender script: models every street prop, plant, weapon, boat and helicopter -> props.glb
   blender -b --factory-startup -P build_props.py -- out.glb [preview.png]"""
import bpy,bmesh,sys,math,random
from mathutils import Vector,Matrix,noise
argv=sys.argv[sys.argv.index('--')+1:]; OUT=argv[0]; PREV=argv[1] if len(argv)>1 else None
bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(7); tau=math.tau
MATS={}
def mat(n,c,ro=.7,me=0,em=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=ro; p.inputs['Metallic'].default_value=me
    if em: p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=em
    MATS[n]=m
for a in [('steel',(.33,.34,.36),.45,.8),('dark',(.03,.032,.035),.5),('green',(.02,.10,.06),.5),('wood',(.28,.16,.08),.8),('woodl',(.5,.35,.2),.8),('red',(.55,.03,.02),.5),('yellow',(.8,.45,.02),.5),('white',(.8,.8,.78),.5),('conc',(.45,.44,.42),.9),('orange',(.85,.2,.02),.6),('blue',(.03,.13,.35),.5),('teal',(.03,.30,.32),.5),('cloth',(.85,.35,.22),.9),('cloth2',(.9,.86,.75),.9),('trunk',(.20,.15,.11),.95),('bark',(.10,.075,.055),.95),('frond',(.075,.17,.035),.6),('frond2',(.14,.20,.05),.7),('dead',(.33,.24,.12),.9),('leaf',(.05,.13,.025),.7),('leaf2',(.10,.19,.04),.7),('leaf3',(.035,.095,.03),.7),('glass',(.05,.08,.10),.05),('gun',(.022,.023,.026),.38,.6),('gunw',(.16,.07,.03),.5),('lamp',(1,.85,.6),.3,0,4),('sigR',(1,.05,.02),.3,0,.001),('sigY',(1,.55,.03),.3,0,.001),('sigG',(.05,1,.35),.3,0,.001),('screen',(.25,.6,.9),.2,0,1.5),('rust',(.25,.10,.05),.9),('pink',(.8,.25,.35),.8),('leather',(.07,.03,.018),.5),('brass',(.7,.45,.12),.3,1),('ballm',(.7,.25,.06),.8)]: mat(*a)
cur=None
class Prop:
    def __init__(s,name): s.name=name; s.bm=bmesh.new(); s.m=[]
    def mi(s,n):
        if n not in s.m: s.m.append(n)
        return s.m.index(n)
    def _add(s,b,n,mx=None):
        i=s.mi(n)
        if mx: bmesh.ops.transform(b,matrix=mx,verts=b.verts)
        for f in b.faces: f.material_index=i
        me=bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); s.bm.from_mesh(me); bpy.data.meshes.remove(me)
    def box(s,c,z,n,bev=.01,rot=None):
        b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=z,verts=b.verts)
        if bev: bmesh.ops.bevel(b,geom=b.edges[:],offset=min(bev,min(z)*.45),segments=1,affect='EDGES')
        s._add(b,n,Matrix.Translation(c)@(Matrix.Rotation(rot[1],4,rot[0]) if rot else Matrix()))
    def cyl(s,c,r,l,n,ax='Z',seg=12,r2=None):
        b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=l); R={'Z':Matrix(),'X':Matrix.Rotation(math.pi/2,4,'Y'),'Y':Matrix.Rotation(-math.pi/2,4,'X')}[ax]; s._add(b,n,Matrix.Translation(c)@R)
    def ball(s,c,r,n,seg=12,sc=(1,1,1)):
        b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=max(4,seg*2//3),radius=r); s._add(b,n,Matrix.Translation(c)@Matrix.Diagonal((*sc,1)))
    def tube(s,pts,r,n,seg=6,closed=False):
        b=bmesh.new(); N=len(pts); rg=[]; rf=r if callable(r) else (lambda t:r)
        for i,p in enumerate(pts):
            a=Vector(pts[(i-1)%N if closed else max(i-1,0)]); c=Vector(pts[(i+1)%N if closed else min(i+1,N-1)]); t=(c-a).normalized(); u=t.cross(Vector((.02,.03,1)) if abs(t.z)<.95 else Vector((1,0,.01))).normalized(); v=t.cross(u); q=rf(i/max(1,N-1))
            rg.append([b.verts.new(Vector(p)+(u*math.cos(k/seg*tau)+v*math.sin(k/seg*tau))*q) for k in range(seg)])
        for i in range(N if closed else N-1):
            A,B=rg[i],rg[(i+1)%N]
            for k in range(seg): b.faces.new((A[k],A[(k+1)%seg],B[(k+1)%seg],B[k]))
        if not closed: b.faces.new(rg[0]); b.faces.new(rg[-1])
        bmesh.ops.recalc_face_normals(b,faces=b.faces); s._add(b,n)
    def quad(s,pts,n):
        b=bmesh.new(); b.faces.new([b.verts.new(p) for p in pts]); s._add(b,n)
    def faces(s,vs,fs,n):
        b=bmesh.new(); V=[b.verts.new(v) for v in vs]; [b.faces.new([V[i] for i in f]) for f in fs]; s._add(b,n)
    def done(s,ang=40):
        me=bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free(); o=bpy.data.objects.new(s.name,me); bpy.context.collection.objects.link(o)
        for n in s.m: me.materials.append(MATS[n])
        for p in me.polygons: p.use_smooth=True
        bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang)); o.select_set(False); print('PROP',s.name,sum(len(p.vertices)-2 for p in me.polygons)); return o
def palm(name,H,lean,nf,seed):
    random.seed(seed); p=Prop(name); pts=[(lean*(t/9)**1.8,.12*lean*math.sin(t*.5),H*t/9) for t in range(10)]; p.tube(pts,lambda t:.21-.10*t+(.10 if t<.06 else 0),'trunk',9); top=Vector(pts[-1])
    p.ball(top,.24,'dead',8,(1,1,1.2))
    for k in range(nf):
        az=k*2.399+random.random()*.3; el=math.radians(68-118*(k/nf)**.9); Lf=random.uniform(2.3,2.9); dead=k>nf-5; mt='dead' if dead else ('frond' if k%3 else 'frond2')
        prev=top.copy(); d=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))); S=9; P=[prev.copy()]; 
        for i in range(S): d=(d+Vector((0,0,-.13-.012*i))).normalized(); prev=prev+d*(Lf/S); P.append(prev.copy())
        vs=[];fs=[]
        for i in range(S): # leaflets in pairs along the rib
            a,b=P[i],P[i+1]; t=(b-a).normalized(); sd=t.cross(Vector((0,0,1))).normalized(); up=sd.cross(t); ln=.78*math.sin(math.pi*min(1,(i+1.3)/(S+1.1)))**.7
            for e in (1,-1):
                for h in (0,.5):
                    o=a.lerp(b,h); tip=o+sd*e*ln+t*ln*.62-up*ln*.42; w=t*.10; n=len(vs); vs+=[o-w*.3,o+w,tip]; fs.append((n,n+1,n+2))
        p.faces(vs,fs,mt); p.tube([tuple(x) for x in P[::2]],lambda t:.022*(1-t)+.004,mt,3)
    for k in range(5): p.ball(top+Vector((math.cos(k*1.3)*.2,math.sin(k*1.3)*.2,-.22)),.10,'leaf2',6)
    p.done(70)
palm('palmA',8.6,.9,24,1); palm('palmB',6.4,-1.3,22,5)
def tree(name,H,R,seed,cols):
    random.seed(seed); p=Prop(name); tips=[]
    def br(a,d,l,r,dep):
        pts=[a]; c=Vector(a); 
        for i in range(3): d=(d+Vector((random.uniform(-.18,.18),random.uniform(-.18,.18),.05))).normalized(); c=c+d*l/3; pts.append(tuple(c))
        p.tube(pts,lambda t:r*(1-.4*t),'bark',6 if dep<2 else 4)
        if dep>=2: tips.append(c); return
        for k in range(4 if dep==0 else 3):
            az=k*tau/(4 if dep==0 else 3)+random.random(); e=random.uniform(.45,1.0); br(tuple(c),Vector((math.cos(az)*math.cos(e),math.sin(az)*math.cos(e),math.sin(e))),l*.68,r*.58,dep+1)
    br((0,0,0),Vector((0,0,1)),H*.42,.17,0)
    for c in tips:
        vs=[];fs=[]
        for q in range(46):
            u=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,.8))).normalized()*R*random.uniform(.55,1.0); o=c+u; n=(u.normalized()+Vector((random.uniform(-.6,.6),random.uniform(-.6,.6),random.uniform(-.2,.8)))).normalized(); a=n.orthogonal().normalized(); b=n.cross(a); s=random.uniform(.2,.36); k=len(vs); vs+=[o-a*s,o-b*s*.6,o+a*s,o+b*s*.6]; fs.append((k,k+1,k+2,k+3))
        p.faces(vs,fs,random.choice(cols))
    p.done(20)
tree('treeA',6.2,.95,3,['leaf','leaf2','leaf']); tree('treeB',7.6,1.1,9,['leaf3','leaf','leaf3'])
p=Prop('bush'); vs=[];fs=[]; random.seed(2)
for q in range(170):
    u=Vector((random.gauss(0,1),random.gauss(0,1),abs(random.gauss(0,1)))).normalized(); o=Vector((u.x*.75,u.y*.75,u.z*.8+.05))*random.uniform(.75,1); a=(u+Vector((random.uniform(-.5,.5),)*3)).normalized().orthogonal().normalized(); b=u.cross(a); s=random.uniform(.09,.15); k=len(vs); vs+=[o-a*s,o-b*s*.6,o+a*s,o+b*s*.6]; fs.append((k,k+1,k+2,k+3))
p.faces(vs,fs,'leaf2'); p.ball((0,0,.3),.55,'leaf3',8,(1,1,1)); p.done(20)
p=Prop('streetlight'); p.cyl((0,0,.25),.16,.5,'dark',seg=10,r2=.1); p.tube([(0,0,.4),(0,0,7.2),(.15,0,7.8),(.7,0,8.15),(1.9,0,8.25)],lambda t:.085-.035*t,'dark',8); p.box((2.1,0,8.2),(.75,.26,.12),'dark',.04); p.box((2.12,0,8.13),(.55,.19,.03),'lamp',.01); p.done()
p=Prop('signal'); p.cyl((0,0,.3),.15,.6,'dark'); p.tube([(0,0,.4),(0,0,5.9),(.3,0,6.2),(4.6,0,6.35)],lambda t:.09-.03*t,'dark',8); 
for x in (2.6,4.5): p.box((x,0,5.85),(.34,.26,1.02),'yellow',.03)
p.box((0,-.2,3.0),(.30,.22,.9),'yellow',.03); p.done()
p=Prop('hydrant'); p.cyl((0,0,.05),.17,.1,'red'); p.cyl((0,0,.35),.115,.6,'red'); p.ball((0,0,.66),.13,'red'); p.cyl((0,0,.8),.035,.09,'steel',seg=6); p.cyl((0,0,.45),.055,.4,'steel','X',8); p.cyl((0,-.13,.42),.075,.14,'steel','Y',8); p.done()
p=Prop('bench')
for i in range(4): p.box((0,-.16+.13*i,.45),(1.8,.10,.035),'woodl',.008)
for i in range(3): p.box((0,.30+.03*i,.60+.14*i),(1.8,.03,.10),'woodl',.008)
for x in (-.75,.75): p.tube([(x,-.22,0),(x,-.2,.42),(x,.25,.43),(x,.38,.95)],.025,'dark'); p.tube([(x,.25,.43),(x,.3,0)],.025,'dark')
p.done()
p=Prop('bin'); p.cyl((0,0,.45),.27,.9,'green',seg=16,r2=.3); p.cyl((0,0,.93),.32,.08,'dark',seg=16,r2=.22); p.cyl((0,0,.92),.17,.1,'dark',seg=12); p.done()
p=Prop('dumpster'); p.box((0,0,.72),(1.9,1.1,1.1),'green',.04); p.box((0,0,1.31),(1.96,1.18,.07),'dark',.02); [p.box((x,-.57,.72),(.06,.05,1.0),'green',.01) for x in (-.9,-.45,0,.45,.9)]; [p.cyl((x,y,.09),.09,.06,'dark','X') for x in (-.8,.8) for y in (-.4,.4)]; p.done()
p=Prop('busstop'); [p.box((x,y,1.25),(.07,.07,2.5),'dark',.01) for x in (-1.8,1.8) for y in (-.6,.6)]; p.box((0,0,2.55),(4.0,1.6,.10),'dark',.03); p.box((0,.62,1.35),(3.5,.03,1.9),'glass',0); p.box((-1.8,0,1.35),(.06,1.1,1.9),'blue',.01); p.box((-1.83,0,1.35),(.03,.95,1.7),'screen',0); p.box((.2,.35,.48),(2.6,.4,.06),'woodl',.01); [p.box((x,.35,.22),(.06,.3,.45),'dark',.01) for x in (-.8,1.2)]; p.done()
for nm,cl in (('parasol','cloth'),('parasol2','teal')):
    p=Prop(nm); p.cyl((0,0,1.2),.025,2.4,'white',seg=8); vs=[(0,0,2.55)]+[(1.35*math.cos(k/16*tau),1.35*math.sin(k/16*tau),2.05) for k in range(16)]; p.faces(vs,[(0,1+k,1+(k+1)%16) for k in range(0,16,2)],cl); p.faces(vs,[(0,1+k,1+(k+1)%16) for k in range(1,16,2)],'cloth2'); p.done(5)
p=Prop('lounger'); p.box((0,-.25,.32),(.62,1.3,.06),'cloth2',.02); p.box((0,.62,.52),(.62,.72,.06),'cloth2',.02,('X',.6)); [p.box((x,y,.15),(.05,.05,.3),'white',.005) for x in (-.27,.27) for y in (-.8,.3)]; p.done()
p=Prop('hoop'); p.tube([(0,0,0),(0,0,2.9),(0,-.5,3.4),(0,-1.0,3.4)],.07,'dark',8); p.box((0,-1.06,3.4),(1.8,.05,1.1),'white',.01); p.box((0,-1.095,3.25),(.6,.01,.45),'red',0); p.box((0,-1.1,3.25),(.52,.012,.37),'white',0); p.tube([(.23*math.cos(k/16*tau),-1.36+.23*math.sin(k/16*tau),3.05) for k in range(16)],.014,'orange',5,True); [p.tube([(.23*math.cos(k/10*tau),-1.36+.23*math.sin(k/10*tau),3.05),(.13*math.cos(k/10*tau+.3),-1.36+.13*math.sin(k/10*tau+.3),2.65)],.005,'white',3) for k in range(10)]; p.done()
for nm,cl in (('contA','rust'),('contB','teal'),('contC','blue'),('contD','orange')):
    p=Prop(nm); p.box((0,0,1.3),(2.3,6.0,2.5),cl,.02)
    for y in range(12): p.box((1.17,-2.7+y*.49,1.3),(.06,.24,2.2),cl,0); p.box((-1.17,-2.7+y*.49,1.3),(.06,.24,2.2),cl,0)
    [p.box((x,y,1.3),(.14,.14,2.6),cl,.01) for x in (-1.15,1.15) for y in (-3,3)]; [p.box((x,y,z),(.1,6.1,.12),cl,0) for x in (-1.16,1.16) for y in (0,) for z in (.06,2.55)]; [p.cyl((x,-3.05,1.3),.025,2.3,'steel',seg=6) for x in (-.7,-.25,.25,.7)]; p.done()
p=Prop('crane') # ship-to-shore gantry crane
for x in (-9,9):
    for y in (-7,7): p.box((x,y,14),(1.2,1.2,28),'orange',.05)
    p.box((x,0,8),(1,14,1.2),'orange',.05); p.box((x,0,27),(1.2,15,1.4),'orange',.05); p.tube([(x,-7,9),(x,7,26)],.35,'orange'); 
for y in (-7,7): p.box((0,y,9),(18,1,1.3),'orange',.05); p.box((0,y,27.5),(18,1.1,1.6),'orange',.05)
for x in (-2.2,2.2): p.box((x,-14,29.5),(.9,70,1.8),'orange',.05)
for k in range(12): p.box((0,-46+k*6,29.5),(4.4,.5,.6),'orange',0)
p.tube([(0,7,28),(0,2,46)],.5,'orange'); p.tube([(0,-7,28),(0,2,46)],.5,'orange'); p.tube([(0,2,46),(0,-44,30)],.16,'dark'); p.tube([(0,2,46),(0,-24,30)],.16,'dark'); p.tube([(0,2,46),(0,20,30)],.16,'dark'); p.box((0,6,32),(6,7,4),'white',.1); p.box((2.5,-20,27.2),(2.2,2.6,2.4),'glass',.1); p.tube([(0,-26,29),(0,-26,14)],.08,'dark'); p.box((0,-26,13.8),(6,2.4,.5),'yellow',.05); [p.box((x,y,.6),(2,3,1.2),'dark',.1) for x in (-9,9) for y in (-7,7)]; p.done()
p=Prop('ac'); p.box((0,0,.6),(1.6,1.2,1.0),'steel',.03); p.cyl((0,0,1.13),.45,.08,'dark',seg=16); [p.box((.81,0,.3+.11*k),(.02,1.0,.05),'dark',0) for k in range(6)]; p.done()
p=Prop('tank'); [p.cyl((math.cos(a)*1.2,math.sin(a)*1.2,1.3),.08,2.6,'dark',seg=6) for a in (.78,2.36,3.93,5.5)]; p.cyl((0,0,3.9),1.6,2.8,'wood',seg=20); p.cyl((0,0,5.8),1.75,1.0,'dark',seg=20,r2=.05); [p.cyl((0,0,z),1.63,.06,'dark',seg=20) for z in (2.8,3.6,4.4,5.2)]; p.done()
p=Prop('cone'); p.box((0,0,.02),(.4,.4,.04),'orange',.005); p.cyl((0,0,.37),.14,.68,'orange',seg=14,r2=.03); p.cyl((0,0,.42),.11,.13,'white',seg=14,r2=.088); p.done()
p=Prop('barrier'); p.faces([(-1.5,-.3,0),(1.5,-.3,0),(1.5,.3,0),(-1.5,.3,0),(-1.5,-.2,.25),(1.5,-.2,.25),(1.5,.2,.25),(-1.5,.2,.25),(-1.5,-.09,.85),(1.5,-.09,.85),(1.5,.09,.85),(-1.5,.09,.85)],[(0,1,5,4),(4,5,9,8),(2,3,7,6),(6,7,11,10),(8,9,10,11),(1,2,6,5),(5,6,10,9),(3,0,4,7),(7,4,8,11)],'conc'); p.done(20)
p=Prop('mailbox'); p.box((0,0,.65),(.5,.5,.8),'blue',.03); p.cyl((0,0,1.05),.25,.5,'blue','X',16); [p.box((x,y,.13),(.05,.05,.26),'dark',0) for x in (-.2,.2) for y in (-.2,.2)]; p.box((0,-.24,1.05),(.34,.04,.04),'steel',0); p.done()
p=Prop('meter'); p.cyl((0,0,.55),.03,1.1,'steel',seg=8); p.box((0,0,1.22),(.16,.11,.26),'dark',.04); p.box((0,-.057,1.25),(.10,.01,.08),'screen',0); p.done()
p=Prop('pole'); p.cyl((0,0,4.6),.14,9.2,'wood',seg=8,r2=.10); p.box((0,0,8.5),(2.4,.12,.14),'wood',.01); p.box((0,0,7.7),(1.8,.12,.12),'wood',.01); [p.cyl((x,0,8.66),.05,.18,'glass',seg=6) for x in (-1.1,-.5,.5,1.1)]; p.cyl((.32,0,7.0),.2,.75,'steel',seg=10); p.done()
p=Prop('fence'); [p.cyl((x,0,.9),.03,1.8,'steel',seg=6) for x in (-1.5,1.5)]; p.tube([(-1.5,0,1.78),(1.5,0,1.78)],.02,'steel',4); [p.tube([(-1.5+k*.3,0,0),(-1.5+k*.3+1.75*.55,0,1.75) if k<7 else (1.5,0,(10-k)*.3/.55)],.006,'steel',3) for k in range(10)]; [p.tube([(1.5-k*.3,0,0),(1.5-k*.3-1.75*.55,0,1.75) if k<7 else (-1.5,0,(10-k)*.3/.55)],.006,'steel',3) for k in range(10)]; p.done()
p=Prop('table'); p.cyl((0,0,.73),.42,.03,'white',seg=18); p.cyl((0,0,.37),.03,.72,'dark',seg=8); p.cyl((0,0,.02),.25,.03,'dark',seg=12)
for e in (1,-1): p.box((0,e*.75,.44),(.42,.40,.035),'teal',.01); p.box((0,e*.95,.72),(.42,.03,.36),'teal',.01); [p.cyl((x,e*.75+y,.22),.014,.44,'dark',seg=5) for x in (-.18,.18) for y in (-.17,.17)]
p.done()
p=Prop('billboard'); [p.cyl((x,.3,4),.2,8,'dark',seg=10) for x in (-3,3)]; p.box((0,.2,9.5),(12.2,.3,4.4),'dark',.05); p.box((0,-.3,7.1),(12,.7,.06),'steel',0); p.done()
p=Prop('stall'); p.box((0,0,.55),(2.6,1.5,1.1),'teal',.03); p.box((0,-.1,1.13),(2.8,1.8,.07),'woodl',.01); [p.cyl((x,y,1.6),.03,2.1,'white',seg=6) for x in (-1.3,1.3) for y in (-.8,.7)]
for k in range(8): p.box((-1.3+.371*k,0-.1,2.72),(.37,2.1,.05),'cloth' if k%2 else 'cloth2',0)
[p.box((-.9+.45*k,-.35,1.25),(.3,.4,.18),c,.03) for k,c in enumerate(['red','yellow','leaf2','orange','pink'])]; p.done()
p=Prop('campfire'); [p.tube([(math.cos(a)*.35,math.sin(a)*.35,.05),(0,0,.3)],.045,'bark',6) for a in (0,1.25,2.5,3.8,5.0)]; [p.ball((math.cos(k*.785)*.5,math.sin(k*.785)*.5,.07),.12,'conc',6) for k in range(8)]; p.done()
# weapons: barrel along -Y, grip at origin
p=Prop('pistol'); p.box((0,-.065,.055),(.026,.20,.034),'gun',.005); p.box((0,-.055,.028),(.024,.16,.022),'gun',.004); p.box((0,.015,-.025),(.026,.048,.11),'gun',.008,('X',.22)); p.tube([(0,-.028,.015),(0,-.032,-.018),(0,-.062,-.018),(0,-.072,.018)],.0035,'gun',5); p.cyl((0,-.168,.057),.007,.012,'steel','Y',8); p.done()
p=Prop('smg'); p.box((0,-.08,.05),(.042,.34,.062),'gun',.008); p.cyl((0,-.30,.055),.012,.14,'gun','Y',8); p.box((0,.015,-.03),(.032,.05,.12),'gun',.008,('X',.2)); p.box((0,-.10,-.07),(.026,.045,.20),'gun',.005,('X',-.08)); p.box((0,-.2,-.005),(.03,.03,.07),'gun',.006); p.tube([(0,.09,.065),(0,.28,.06),(0,.29,-.03)],.011,'gun',6); p.box((0,-.06,.093),(.02,.1,.022),'gun',.004); p.done()
p=Prop('shotgun'); p.cyl((0,-.36,.062),.012,.58,'gun','Y',10); p.cyl((0,-.32,.034),.012,.48,'gun','Y',10); p.cyl((0,-.30,.036),.023,.19,'gunw','Y',10); p.box((0,-.02,.045),(.036,.20,.06),'gun',.006); p.box((0,.06,-.0),(.032,.12,.045),'gunw',.01,('X',-.55)); p.box((0,.22,-.03),(.036,.26,.09),'gunw',.015,('X',-.16)); p.done()
p=Prop('bat'); p.cyl((0,-.33,.02),.016,.5,'woodl','Y',10,r2=.028); p.cyl((0,-.68,.02),.028,.24,'woodl','Y',10,r2=.034); p.cyl((0,.07,.02),.02,.34,'dark','Y',10); p.done()
p=Prop('phone'); p.box((0,0,0),(.072,.009,.15),'dark',.004); p.box((0,-.0052,0),(.064,.001,.138),'screen',0); p.done()
p=Prop('briefcase'); p.box((0,0,.17),(.46,.13,.33),'leather',.02); p.tube([(-.07,0,.34),(-.06,0,.39),(.06,0,.39),(.07,0,.34)],.01,'dark',6); [p.box((x,-.067,.28),(.04,.01,.025),'brass',0) for x in (-.15,.15)]; p.done()
p=Prop('ball'); p.ball((0,0,0),.12,'ballm',18); p.done()
p=Prop('bottle'); p.cyl((0,0,.08),.03,.16,'glass',seg=10); p.cyl((0,0,.2),.03,.08,'glass',seg=10,r2=.012); p.cyl((0,0,.255),.012,.03,'red',seg=8); p.done()
p=Prop('broom'); p.cyl((0,0,.75),.013,1.5,'woodl',seg=6); p.box((0,0,.08),(.34,.07,.16),'yellow',.01); p.done()
# helicopter (nose -Y)
p=Prop('heli'); b=[(-2.6,.02,.0),(-2.45,.42,-.05),(-1.9,.78,0),(-1.1,1.0,.08),(0,1.05,.1),(.9,.95,.15),(1.7,.55,.4),(2.6,.26,.58),(4.8,.17,.72),(6.4,.11,.82)]; vs=[];fs=[]; S=16
for y,r,z in b: vs+=[(r*.82*math.cos(k/S*tau),y,1.5+z+r*math.sin(k/S*tau)*(.95 if r>.4 else 1)) for k in range(S)]
for i in range(len(b)-1): fs+=[(i*S+k,i*S+(k+1)%S,(i+1)*S+(k+1)%S,(i+1)*S+k) for k in range(S)]
gl=[f for f in fs if f[0]//S<3 and 0<=f[0]%S<8]; p.faces(vs,[f for f in fs if f not in gl],'blue'); p.faces(vs,gl,'glass'); p.box((0,.3,2.75),(.7,1.6,.4),'white',.1); p.cyl((0,.1,3.05),.08,.5,'dark'); p.box((0,6.3,2.9),(.07,.7,1.2),'white',.02,('X',-.35)); p.box((0,5.4,2.35),(1.8,.4,.05),'white',.02)
for x in (-.95,.95): p.tube([(x,-2.3,.35),(x,-1.9,.1),(x,1.7,.1)],.05,'dark'); [p.tube([(x,y,.1),(x*.55,y,.75)],.035,'dark') for y in (-1.0,.9)]
p.cyl((0,-2.0,.62),.16,.2,'dark'); p.cyl((0,-2.0,.5),.13,.03,'lamp'); p.done(50)
p=Prop('rotor'); [p.box((0,0,0),(.22,10.2,.025),'dark',0,('Z',k*math.pi/2)) for k in (0,1)]; p.cyl((0,0,0),.2,.16,'dark'); p.done()
p=Prop('boat'); S=12; vs=[];fs=[]; st=[(-3.3,.02,.95,.55),(-2.6,.55,.92,.12),(-1.6,.95,.86,-.12),(-.4,1.13,.80,-.2),(1.2,1.16,.76,-.22),(2.9,1.10,.74,-.2)]
for y,w,t,k in st: vs+=[(-w,y,t),(-w*.93,y,t*.45),(-w*.55,y,k+.12),(0,y,k),(w*.55,y,k+.12),(w*.93,y,t*.45),(w,y,t)]
for i in range(len(st)-1): fs+=[(i*7+k,(i+1)*7+k,(i+1)*7+k+1,i*7+k+1) for k in range(6)]
n=(len(st)-1)*7; fs.append(tuple(n+k for k in range(7))); p.faces(vs,fs,'white'); dk=[]; 
p.faces([(0,-3.3,.95),(-.55,-2.6,.95),(-.95,-1.6,.92),(-1.1,-.6,.86),(1.1,-.6,.86),(.95,-1.6,.92),(.55,-2.6,.95)],[(0,1,2,3,4,5,6)],'teal'); p.box((0,1.2,.25),(2.1,3.4,.06),'woodl',0); [p.box((e*1.1,1.15,.60),(.12,3.5,.36),'white',.03) for e in (1,-1)]; p.box((0,2.85,.5),(2.2,.12,.55),'white',.03)
p.faces([(-.95,-.6,.9),(.95,-.6,.9),(.8,-.1,1.42),(-.8,-.1,1.42)],[(0,1,2,3)],'glass'); p.box((.45,.35,.75),(.6,.3,.5),'white',.05); [p.box((x,1.0,.55),(.55,.5,.3),'cloth2',.06) for x in (-.5,.5)]; [p.box((x,1.25,.9),(.55,.12,.5),'cloth2',.05) for x in (-.5,.5)]; p.box((0,2.4,.55),(1.8,.5,.3),'cloth2',.06); p.box((0,3.15,.75),(.45,.5,.75),'dark',.08); p.done(35)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',export_texcoords=False,export_apply=True)
if PREV:
    obs=[o for o in bpy.data.objects if o.type=='MESH']; x=0;row=0
    for o in obs:
        d=o.dimensions; w=max(d.x,d.y); s=min(1.0,2.0/max(w,d.z)) if max(w,d.z)>2 else min(6,1.5/max(w,d.z)); o.scale=(s,)*3; o.location=(x,row*3.0,0 if o.name not in('pistol','smg','shotgun','bat','phone','ball','rotor','boat') else .5); o.rotation_euler=(0,0,.6 if o.name not in('pistol','smg','shotgun','bat') else 1.2); x+=2.4
        if x>2.4*9: x=0;row+=1
    sc=bpy.context.scene; bpy.ops.mesh.primitive_plane_add(size=200); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.75,1,1); s=bpy.data.lights.new('s','SUN'); s.energy=3.5; so=bpy.data.objects.new('s',s); sc.collection.objects.link(so); so.rotation_euler=(.7,.35,.3)
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; t=Vector((10.5,row*1.5,0)); co.location=t+Vector((0,-22,19)); co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler(); c.lens=42; sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.render.resolution_x=1500; sc.render.resolution_y=1000; sc.render.filepath=PREV; bpy.ops.render.render(write_still=True)
