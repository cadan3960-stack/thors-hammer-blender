"""Blender script: procedurally models the game's original vehicle fleet and exports one GLB each.
   blender -b --factory-startup -P build_cars.py -- <outdir> [preview.png] [only]"""
import bpy, bmesh, sys, math, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
argv=sys.argv[sys.argv.index('--')+1:]; OUT=argv[0]; PREV=argv[1] if len(argv)>1 else None; ONLY=argv[2].split(',') if len(argv)>2 else None
os.makedirs(OUT,exist_ok=True)
MC=dict(paint=(.5,.04,.03,1,.3,.25),paint2=(.9,.9,.9,1,.3,.25),glass=(.02,.03,.035,.45,.03,0),black=(.018,.018,.02,1,.55,0),chrome=(.75,.76,.78,1,.15,1),head=(.9,.93,1,1,.08,0),tail=(.45,.01,.01,1,.15,0),amber=(.8,.3,.02,1,.2,0),tire=(.02,.02,.021,1,.85,0),rim=(.55,.56,.58,1,.25,.9),inner=(.06,.055,.05,1,.8,0),plate=(.85,.85,.8,1,.5,0),red=(.7,.01,.02,1,.2,0),blue=(.01,.05,.8,1,.2,0))
def mats():
    for n,(r,g,b,a,ro,me) in MC.items():
        m=bpy.data.materials.new(n); m.use_nodes=True; p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
        p.inputs['Base Color'].default_value=(r,g,b,1); p.inputs['Roughness'].default_value=ro; p.inputs['Metallic'].default_value=me; p.inputs['Alpha'].default_value=a
        if n.startswith('paint'): p.inputs['Coat Weight'].default_value=1
def M(n): return bpy.data.materials[n]
def pchip(kn,x):
    n=len(kn)
    if x<=kn[0][0]: return kn[0][1]
    if x>=kn[-1][0]: return kn[-1][1]
    h=[kn[i+1][0]-kn[i][0] for i in range(n-1)]; d=[(kn[i+1][1]-kn[i][1])/h[i] for i in range(n-1)]
    m=[d[0]]+[0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1,n-1)]+[d[-1]]
    i=max(j for j in range(n-1) if kn[j][0]<=x); t=(x-kn[i][0])/h[i]
    return (2*t**3-3*t*t+1)*kn[i][1]+(t**3-2*t*t+t)*h[i]*m[i]+(3*t*t-2*t**3)*kn[i+1][1]+(t**3-t*t)*h[i]*m[i+1]
def cr(pts,sub):
    o=[]
    for i in range(len(pts)-1):
        a,b,c,d=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,len(pts)-1)]
        for k in range(sub):
            t=k/sub; o.append(tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in (0,1)))
    return o+[pts[-1]]
def obj(name,bm,parent=None,smooth=40):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def setmat(o,names):
    for n in names: o.data.materials.append(M(n))
def shade(o,ang=35):
    for p in o.data.polygons: p.use_smooth=True
    bpy.context.view_layer.objects.active=o
    with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o],selected_editable_objects=[o]): bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang)) if hasattr(bpy.ops.object,'shade_smooth_by_angle') else None
def box(name,c,s,mat,par,bev=.01,rot=None,seg=1):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(s)*.45),segments=seg,affect='EDGES')
    if rot: bmesh.ops.rotate(bm,matrix=Matrix.Rotation(rot[1],3,rot[0]),verts=bm.verts)
    bmesh.ops.translate(bm,vec=c,verts=bm.verts); o=obj(name,bm,par); setmat(o,[mat]); shade(o,50); return o
def cyl(name,c,r,l,axis,mat,par,seg=20,r2=None):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=l)
    if axis=='X': bmesh.ops.rotate(bm,matrix=Matrix.Rotation(math.pi/2,3,'Y'),verts=bm.verts)
    if axis=='Y': bmesh.ops.rotate(bm,matrix=Matrix.Rotation(math.pi/2,3,'X'),verts=bm.verts)
    bmesh.ops.translate(bm,vec=c,verts=bm.verts); o=obj(name,bm,par); setmat(o,[mat]); shade(o,40); return o
def tube(name,pts,r,mat,par,closed=False,seg=6):
    bm=bmesh.new(); rings=[]; n=len(pts)
    for i,p in enumerate(pts):
        a=Vector(pts[(i-1)%n if closed else max(i-1,0)]); b=Vector(pts[(i+1)%n if closed else min(i+1,n-1)]); t=(b-a).normalized(); u=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((1,0,0))).normalized(); v=t.cross(u)
        rings.append([bm.verts.new(Vector(p)+(u*math.cos(k/seg*math.tau)+v*math.sin(k/seg*math.tau))*r) for k in range(seg)])
    for i in range(n if closed else n-1):
        A,B=rings[i],rings[(i+1)%n]
        for k in range(seg): bm.faces.new((A[k],A[(k+1)%seg],B[(k+1)%seg],B[k]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj(name,bm,par); setmat(o,[mat]); shade(o,60); return o
def wheel(R,wid,style,par):
    """lathe tyre + spoked rim, axle along X, outer face +X"""
    bm=bmesh.new(); S=36; r0=R*.69
    prof=[(-wid/2+.012,r0,0),(-wid/2,r0+.02,0),(-wid/2-.004,R*.86,0),(-wid/2+.02,R*.965,0),(-wid/2+.045,R,0),(wid/2-.045,R,0),(wid/2-.02,R*.965,0),(wid/2+.004,R*.86,0),(wid/2,r0+.02,0),(wid/2-.012,r0,1),(wid/2-.02,r0-.012,1),(wid/2-.07,r0-.03,1),(-wid/2+.012,r0-.03,1),(-wid/2+.012,r0,0)]
    V=[[bm.verts.new((x,r*math.cos(k/S*math.tau),r*math.sin(k/S*math.tau))) for k in range(S)] for x,r,_ in prof]
    for i in range(len(prof)-1):
        for k in range(S):
            f=bm.faces.new((V[i][k],V[i][(k+1)%S],V[i+1][(k+1)%S],V[i+1][k])); f.material_index=1 if prof[i+1][2] and prof[i][2] or i==8 else 0
    n,sw,dish,tw={'five':(5,.075,.03,0),'ten':(10,.032,.02,0),'twist':(7,.05,.035,.22),'steel':(0,0,0,0),'six':(6,.085,.01,0),'split':(5,.03,.03,0)}[style]; xo=wid/2-.03
    def spoke(a0,w0,w1,twist):
        pts=[]; 
        for q,(rr,ww,dx) in enumerate([(.035,w0,-dish),(r0*.55,w0*.85,-dish*.35),(r0-.018,w1,0)]):
            a=a0+twist*q/2; c,s=math.cos(a),math.sin(a)
            for e,xx in ((-1,xo+dx),(1,xo+dx),(1,xo+dx-.035),(-1,xo+dx-.035)): pts.append(bm.verts.new((xx,rr*c-e*ww/2*s,rr*s+e*ww/2*c)))
        for q in range(2):
            for k in range(4): f=bm.faces.new((pts[q*4+k],pts[q*4+(k+1)%4],pts[q*4+4+(k+1)%4],pts[q*4+4+k])); f.material_index=1
    for k in range(n):
        a=k/n*math.tau
        if style=='split': spoke(a-.13,sw,sw*1.1,0); spoke(a+.13,sw,sw*1.1,0)
        else: spoke(a,sw,sw*1.35,tw)
    def disc(x,r,mi,seg=24,x2=None,r2=0):
        c=bm.verts.new((x if x2 is None else x2,0,0)); rg=[bm.verts.new((x,r*math.cos(k/seg*math.tau),r*math.sin(k/seg*math.tau))) for k in range(seg)]
        for k in range(seg): f=bm.faces.new((c,rg[k],rg[(k+1)%seg])); f.material_index=mi
    if style=='steel': disc(xo-.01,r0-.01,1,24,xo+.02)
    disc(xo-.06,r0-.02,2,24); disc(xo-.045,r0*.66,1); disc(xo-dish+.012,.05,1,12,xo-dish+.02)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for f in bm.faces:
        if len(f.verts)==3 and f.normal.x<0: f.normal_flip()
    o=obj('wheel',bm,par); setmat(o,['tire','rim','black']); shade(o,40); return o

def build(name,P):
    bpy.ops.wm.read_factory_settings(use_empty=True); mats()
    root=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(root)
    L,W=P['L'],P['W']; hw=W/2; y0=-L/2; R=P['R']; fa,ra=y0+P['fo'],L/2-P['ro']
    zt=lambda s:pchip(P['top'],s); zs=lambda s:pchip(P['sh'],s); zb=lambda s:pchip(P['bot'],s); wf=lambda s:pchip(P['w'],s)*hw
    nf,nr=P.get('nose',.16),P.get('tailr',.12); sF,sR=P.get('sweepF',.28),P.get('sweepR',.14)
    def section(s,ins):
        w,b,sh,t=wf(s),zb(s),zs(s),zt(s); cl=P.get('crown',.025)
        pts=[(0,b),(.78*w,b),(.95*w,b+.045),(1.*w,b+.34*(sh-b)),(.992*w,b+.72*(sh-b)),(.965*w,sh-.02),(.925*w,sh+.18*(t-sh)+.01),(.62*w,t-.012),(0,t+cl)]
        c=cr(pts,3); zm=b+.52*(t-b); hh=(t-b)/2; k=1-ins/(hh) if hh>0 else 1
        return [(max(0,x-ins*min(1,x/(.3*w))) if ins else x, zm+(z-zm)*max(.05,k)) for x,z in c]
    def sweep(x,y): 
        f=max(0,1-(y-y0)/1.1); r=max(0,1-(L/2-y)/.8); q=(abs(x)/hw)**2.3
        return y+sF*q*f*f*(3-2*f)-sR*q*r*r*(3-2*r)
    ys=[]; K=6
    for i in range(K): a=(i/K)*math.pi/2; ys.append((y0+nf*(1-math.sin(a))*0+nf*(1-math.cos(a)),nf*(1-math.sin(a))*.8))
    a,b=y0+nf,L/2-nr; N=38
    for i in range(N+1): ys.append((a+(b-a)*i/N,0))
    for i in range(1,K+1): q=(i/K)*math.pi/2; ys.append((b+nr*math.sin(q),nr*(1-math.cos(q))*.8))
    bm=bmesh.new(); rows=[]
    for y,ins in ys:
        s=(y-y0)/L; sec=section(s,ins); row=[]
        full=[(x,z) for x,z in sec]+[(-x,z) for x,z in reversed(sec[1:-1])]
        rows.append([bm.verts.new((x,sweep(x,y),z)) for x,z in full])
    n=len(rows[0])
    for A,B in zip(rows,rows[1:]):
        for k in range(n): bm.faces.new((A[k],A[(k+1)%n],B[(k+1)%n],B[k]))
    for row,yy in ((rows[0],y0),(rows[-1],L/2)): # caps: concentric rings
        cz=sum(v.co.z for v in row)/n; prev=row
        for f in (.75,.45,.15):
            new=[bm.verts.new((v.co.x*f if True else 0,sweep(v.co.x*f,yy),cz+(v.co.z-cz)*f)) for v in row]
            for k in range(n): bm.faces.new((prev[k],prev[(k+1)%n],new[(k+1)%n],new[k]))
            prev=new
        bm.faces.new(prev)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); body=obj('body',bm,root); setmat(body,['paint','black'])
    bvh=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get())
    def hit(o,d,off=.004):
        h=bvh.ray_cast(Vector(o),Vector(d)); return None if h[0] is None else h[0]-Vector(d)*off
    # wheel arches
    cb=bmesh.new()
    for y in (fa,ra):
        for sx in (1,-1):
            m=Matrix.Translation((sx*(hw-.12),y,R))@Matrix.Rotation(math.pi/2,4,'Y'); bmesh.ops.create_cone(cb,cap_ends=True,segments=40,radius1=R+P.get('arch',.06),radius2=R+P.get('arch',.06),depth=.5,matrix=m)
    cut=obj('cut',cb); setmat(cut,['black','black']); cuts=[cut]
    for p in cut.data.polygons: p.material_index=1
    if P.get('bed'):
        by0,by1,bz=P['bed']; c=box('bed',(0,(by0+by1)/2,bz+.5),(W*.80,by1-by0,1.0),'black',None,.02); cuts.append(c); 
        c.data.materials.append(M('black')); 
        for p in c.data.polygons: p.material_index=1
    for c in cuts:
        md=body.modifiers.new('b','BOOLEAN'); md.object=c; md.operation='DIFFERENCE'; md.solver='EXACT'
        bpy.context.view_layer.objects.active=body; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c)
    for y in (fa,ra): # arch lips
        for sx in (1,-1):
            pts=[]
            for k in range(0,25):
                a=math.radians(-12+204*k/24); yy,zz=y+(R+P.get('arch',.06)+.002)*math.cos(a),R+(R+P.get('arch',.06)+.002)*math.sin(a); h=hit((sx*2,yy,zz),(-sx,0,0),.0)
                if h: pts.append(h)
            if len(pts)>4: tube('lip',pts,P.get('lip',.016),P.get('lipm','paint'),root)
    # greenhouse
    g=P['cab']; G0,G1=g['y0'],g['y1']; rt=lambda y:pchip(g['roof'],y); belt=lambda y:zs((y-y0)/L)-.015
    uys=sorted(set([round(G0+(G1-G0)*i/26,4) for i in range(27)]+[round(v,4) for p in g['pil'] for v in p]+[round(g['rf'],4),round(g['rr'],4)]))
    bm=bmesh.new(); rows=[]; rail=g.get('rail',.055)
    for y in uys:
        s=(y-y0)/L; zr=rt(y); zbl=min(belt(y),zr); wb=wf(s)*g.get('wb',.925); k=max(0,min(1,(zr-zbl)/(g['h']-P['belt']))); wr=wb-(wb-hw*g['wr'])*k
        side=[(wb+(wr-wb)*t+math.sin(t*math.pi)*.018*k,zbl+(zr-.05*k-zbl)*t) for t in (0,.25,.5,.75,.93)]
        c=cr([(wr+.0,zr-.05*k),(wr-rail*.9,zr-.012*k),(wr*.6,zr+.012*k),(0,zr+.02*k)],3)
        half=side+c; rows.append([bm.verts.new((x,y,z)) for x,z in half]+[bm.verts.new((-x,y,z)) for x,z in reversed(half[:-1])])
    n=len(rows[0]); ns=5; 
    for i,(A,B) in enumerate(zip(rows,rows[1:])):
        ym=(uys[i]+uys[i+1])/2
        for k in range(n-1):
            kk=k if k<n//2 else n-2-k
            try: f=bm.faces.new((A[k],A[k+1],B[k+1],B[k]))
            except ValueError: continue
            pil=any(a<=ym<=b for a,b in g['pil'])
            if kk<ns-1: gl=not pil and not (g.get('blind') and ym>g['blind'])
            elif kk<ns+2: gl=False
            else: gl=ym<g['rf'] or (ym>g['rr'] and not g.get('blindr'))
            f.material_index=1 if gl else 0
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if sum(f.normal.z for f in bm.faces)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0015); cab=obj('cab',bm,root); setmat(cab,['paint','glass'])
    # projected outlines
    def line(pts,ax,r=.0045,mat='black',closed=False,dens=.05):
        o=[]
        seq=list(zip(pts,pts[1:]+([pts[0]] if closed else [])))
        for a,b in (seq if closed else seq[:len(pts)-1]):
            m=max(1,int(math.dist(a,b)/dens))
            for i in range(m): o.append((a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m))
        if not closed: o.append(pts[-1])
        res=[]
        for u,v in o:
            h={'L':lambda:hit((3,u,v),(-1,0,0),0),'R':lambda:hit((-3,u,v),(1,0,0),0),'F':lambda:hit((u,-5,v),(0,1,0),0),'B':lambda:hit((u,5,v),(0,-1,0),0),'T':lambda:hit((u,v,4),(0,0,-1),0)}[ax]()
            if h: res.append(h)
        if len(res)>1: tube('line',res,r,mat,root,closed and len(res)==len(o),4)
    def patch(poly,ax,mat,off=.011,thick=0,step=.03,par=None):
        bm=bmesh.new(); f=bm.faces.new([bm.verts.new((u,v,0)) for u,v in poly]); us=[p[0] for p in poly]; vs=[p[1] for p in poly]
        for q,(lo,hi) in enumerate(((min(us),max(us)),(min(vs),max(vs)))):
            k=lo+step
            while k<hi-.004:
                co=(k,0,0) if q==0 else (0,k,0); no=(1,0,0) if q==0 else (0,1,0); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no); k+=step
        D={'L':((-1,0,0),lambda u,v:(3,u,v)),'R':((1,0,0),lambda u,v:(-3,u,v)),'F':((0,1,0),lambda u,v:(u,-5,v)),'B':((0,-1,0),lambda u,v:(u,5,v)),'T':((0,0,-1),lambda u,v:(u,v,4))}[ax]; bad=[]
        for v in bm.verts:
            h=hit(D[1](v.co.x,v.co.y),D[0],off)
            if h: v.co=h
            else: bad.append(v)
        bmesh.ops.delete(bm,geom=bad,context='VERTS'); bm.normal_update()
        d=Vector(D[0])
        if sum(f.normal.dot(d) for f in bm.faces)>0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
        o=obj('patch',bm,par or root); setmat(o,[mat]); shade(o,60); return o
    def sym(poly,ax,mat,**k): patch(poly,ax,mat,**k); patch([(-u,v) for u,v in poly],ax,mat,**k)
    d0,d1=P['door']; zl=P.get('doorz',zb(.5)+.13); bl=belt((d0+d1)/2)
    for sd in 'LR':
        for (a,b) in [(d0,d1)]+([P['door2']] if P.get('door2') else []):
            line([(a+.03,belt(a)-.03),(a,bl-.25),(a+.02,zl+.05),(a+.07,zl),(b-.07,zl),(b-.02,zl+.05),(b,bl-.25),(b,belt(b)-.03)],sd)
            line([(b-.24,bl-.13),(b-.08,bl-.125)],sd,.013,P.get('handle','paint'),dens=.03)
        line([(fa+R+.12,zb(.5)+.075),(ra-R-.12,zb(.5)+.075)],sd,.03,'black')
    hy=P['hood']; line([(-hw*.80,hy[0]),(-hw*.84,hy[1])],'T'); line([(hw*.80,hy[0]),(hw*.84,hy[1])],'T'); line([(-hw*.78,hy[0]),(0,hy[0]-.05),(hw*.78,hy[0])],'T')
    if P.get('trunk'): t0,t1=P['trunk']; line([(-hw*.74,t0),(-hw*.76,t1)],'T'); line([(hw*.74,t0),(hw*.76,t1)],'T')
    for kind,ax,poly,mat in P['front']: (sym if kind=='s' else patch)(poly,ax,mat)
    for u0,u1,z0,z1,nn in P.get('slats',[]):
        for k in range(nn): z=z0+(z1-z0)*(k+.5)/nn; line([(u0,z),(u1,z)],'F',.018,P.get('slatm','chrome'))
    # plates
    for ax,z in (('F',P['plz'][0]),('B',P['plz'][1])): patch([(-.16,z-.08),(.16,z-.08),(.16,z+.08),(-.16,z+.08)],ax,'plate',off=.02,step=.2)
    # mirrors
    my=g['pil'][0][1]+.05 if P.get('mir') is None else P['mir']
    for sx in (1,-1):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=1); bmesh.ops.scale(bm,vec=(.115,.06,.075),verts=bm.verts)
        for v in bm.verts: v.co.y=min(v.co.y,.03)
        bmesh.ops.translate(bm,vec=(sx*(hw+.06),my,belt(my)+.07),verts=bm.verts); o=obj('mir',bm,root); setmat(o,['paint']); shade(o,50)
        box('mg',(sx*(hw+.06),my+.031,belt(my)+.07),(.17,.004,.1),'chrome',root,0); box('ms',(sx*(hw-.03),my,belt(my)+.03),(.14,.03,.03),'black',root,.008)
    for x in P.get('ex',[]):
        for sx in (1,-1): cyl('ex',(sx*x,L/2-.04,zb(.97)+.05),.04,.16,'Y','chrome',root,14); cyl('ex2',(sx*x,L/2+.042,zb(.97)+.05),.031,.01,'Y','black',root,12)
    # interior
    cy=P['seat']; fl=zb(.5)+.12; bw=hw*.84
    box('floor',(0,(d0+min(G1,d1+1.1))/2,fl),(bw*2,min(G1,d1+1.1)-d0+.3,.04),'inner',root,0)
    box('dash',(0,d0+.12,belt(d0)-.10),(bw*1.95,.34,.22),'inner',root,.05,seg=2)
    sh=P.get('seath',fl+.3)
    for sx in (1,-1):
        box('seat',(sx*hw*.42,cy,sh-.09),(.5,.52,.17),'inner',root,.06,seg=2); box('back',(sx*hw*.42,cy+.30,sh+.24),(.48,.14,.62),'inner',root,.06,('X',-.22),2); box('hr',(sx*hw*.42,cy+.40,sh+.62),(.26,.09,.15),'inner',root,.04,('X',-.2),2)
    if P.get('door2') or g.get('rear'):
        box('bench',(0,cy+.95,sh-.06),(bw*1.7,.5,.18),'inner',root,.06); box('benchb',(0,cy+1.24,sh+.24),(bw*1.7,.14,.55),'inner',root,.05,('X',-.25))
    st=bpy.data.objects.new('steer',None); bpy.context.collection.objects.link(st); st.parent=root; st.location=(hw*.42,cy-.50,sh+.36); st.rotation_euler=(math.radians(-62),0,0)
    tube('sw',[(.185*math.cos(k/20*math.tau),.185*math.sin(k/20*math.tau),0) for k in range(20)],.016,'black',st,True); box('sh',(0,0,-.01),(.12,.1,.03),'black',st,.01); box('sb',(0,0,-.005),(.35,.03,.012),'black',st,.004)
    bm=bmesh.new(); bm.from_mesh(body.data)
    q0,q1=G0+.30,(min(G1-.35,g['rr']+.15) if P.get('door2') or g.get('rear') else min(G1-.5,g['rr']))
    for co in ((0,q0,0),(0,q1,0)): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=(0,1,0))
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if q0<f.calc_center_median().y<q1 and f.normal.z>.55 and abs(f.calc_center_median().x)<hw*.90 and f.calc_center_median().z>belt(0)-.25],context='FACES'); bm.to_mesh(body.data); bm.free()
    # split doors out (front left / right)
    bpy.context.view_layer.update()
    for side,sx in (('L',1),('R',-1)):
        piv=bpy.data.objects.new('door'+side,None); bpy.context.collection.objects.link(piv); piv.parent=root; piv.location=(sx*hw*.95,d0,(zl+bl)/2)
        for src in (body,cab):
            bm=bmesh.new(); bm.from_mesh(src.data)
            for co,no in (((0,d0,0),(0,1,0)),((0,d1,0),(0,1,0)))+((((0,0,zl),(0,0,1)),) if src is body else ()):
                bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no)
            def ind(f):
                c=f.calc_center_median(); 
                if not(d0<c.y<d1 and c.x*sx>hw*.45): return False
                if src is body: return c.z>zl and c.z<belt(c.y)+.02 and abs(f.normal.x)>.35 and c.x*sx>hw*.8
                zr=rt(c.y); return c.z<zr-.055
            fs=[f for f in bm.faces if ind(f)]
            if not fs: bm.free(); continue
            nb=bm.copy(); nb.faces.ensure_lookup_table(); ids={f.index for f in fs}; bm.faces.ensure_lookup_table()
            bmesh.ops.delete(nb,geom=[f for f in nb.faces if f.index not in ids],context='FACES'); bmesh.ops.delete(bm,geom=fs,context='FACES'); bm.to_mesh(src.data); bm.free()
            bmesh.ops.translate(nb,vec=-piv.location,verts=nb.verts); d=obj('d'+side+src.name,nb,piv); setmat(d,[m.name for m in src.data.materials])
        box('trim'+side,(-sx*.055,(d1-d0)/2,-.06),(.05,(d1-d0)*.93,(bl-zl)*.82),'inner',piv,.015)
    shade(body,32); shade(cab,32)
    for o in piv_children(root):
        if o.type=='MESH' and o.name.startswith('d'): shade(o,32)
    # extras
    for k,*a in P.get('extra',[]): 
        if k=='box': box('x',a[0],a[1],a[2],root,a[3])
        if k=='cyl': cyl('x',*a,root)
        if k=='tube': tube('x',*a,root)
    # wheels
    for nme,y,sx in (('FL',fa,1),('FR',fa,-1),('RL',ra,1),('RR',ra,-1)):
        e=bpy.data.objects.new('w'+nme,None); bpy.context.collection.objects.link(e); e.parent=root; e.location=(sx*(hw-.02-P['ww']/2),y,R)
        w=wheel(R,P['ww'],P['rim'],e)
        if sx<0: w.rotation_euler=(0,0,math.pi)
    # join static parts by parent to cut node count
    for par in [root]+[o for o in root.children if o.type=='EMPTY' and not o.name.startswith('w')]:
        ch=[c for c in par.children if c.type=='MESH']
        if len(ch)>1:
            for o in bpy.context.selected_objects: o.select_set(False)
            for c in ch: c.select_set(True)
            bpy.context.view_layer.objects.active=ch[0]; bpy.ops.object.join(); 
        if ch: ch[0].name=par.name+'_m'
    tris0=sum(len(p.vertices)-2 for o in bpy.data.objects if o.type=='MESH' for p in o.data.polygons)
    bpy.context.view_layer.update(); parts=[]
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        c=o.copy(); c.data=o.data.copy(); bpy.context.collection.objects.link(c); mw=o.matrix_world.copy(); c.parent=None; c.matrix_world=mw; parts.append(c)
    for o in bpy.context.selected_objects: o.select_set(False)
    for c in parts: c.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); lod=parts[0]; lod.name='lod'; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    md=lod.modifiers.new('d','DECIMATE'); md.ratio=.13; lod.parent=root
    tris=tris0 or sum(len(p.vertices)-2 for o in bpy.data.objects if o.type=='MESH' for p in o.data.polygons)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb',export_format='GLB',export_apply=True,export_texcoords=False,export_yup=True)
    print('CAR',name,tris,os.path.getsize(f'{OUT}/{name}.glb'))
def piv_children(o):
    r=[]
    for c in o.children: r.append(c); r+=piv_children(c)
    return r

def head(x0,x1,z0,z1,sl=.03): return [(x0,z0),(x1,z0+sl),(x1,z1),(x0,z1-sl*.5)]
C={}
C['sedan']=dict(L=4.82,W=1.87,R=.335,ww=.225,rim='ten',fo=.92,ro=1.02,belt=.93,nose=.2,tailr=.14,sweepF=.34,sweepR=.16,
 top=[(0,.62),(.05,.74),(.2,.87),(.30,.93),(.8,1.0),(.93,1.0),(1,.9)],sh=[(0,.60),(.08,.72),(.3,.86),(.55,.93),(.85,.96),(1,.86)],bot=[(0,.26),(.08,.19),(.3,.17),(.8,.18),(1,.30)],w=[(0,.86),(.12,.96),(.3,1),(.75,1),(.92,.96),(1,.88)],
 cab=dict(y0=-1.12,y1=1.72,h=1.45,wr=.66,rf=-.30,rr=.98,roof=[(-1.12,.90),(-.30,1.36),(.15,1.45),(.55,1.445),(.98,1.37),(1.72,.97)],pil=[(-.40,-.36),(.32,.42),(1.14,1.72)],rear=1),
 door=(-.86,.37),door2=(.39,1.25),hood=(-1.16,-2.02),trunk=(1.74,2.25),seat=-.05,plz=(.40,.72),ex=[.58],
 front=[('s','F',head(.50,.86,.60,.72,.035),'head'),('c','F',[(-.42,.50),(.42,.50),(.46,.70),(-.46,.70)],'black'),('c','F',[(-.62,.27),(.62,.27),(.55,.42),(-.55,.42)],'black'),('s','B',[(.42,.76),(.86,.74),(.86,.90),(.46,.88)],'tail'),('c','B',[(-.60,.32),(.60,.32),(.55,.46),(-.55,.46)],'black')],slats=[(-.42,.42,.52,.69,5)])
C['sport']=dict(L=4.42,W=1.96,R=.345,ww=.275,rim='twist',fo=.90,ro=.92,belt=.82,nose=.24,tailr=.12,sweepF=.46,sweepR=.14,crown=.03,
 top=[(0,.50),(.05,.61),(.13,.745),(.22,.815),(.32,.845),(.75,.93),(.92,.95),(1,.88)],sh=[(0,.48),(.06,.62),(.13,.79),(.22,.835),(.33,.79),(.5,.78),(.72,.92),(.9,.92),(1,.84)],bot=[(0,.19),(.1,.13),(.3,.12),(.8,.13),(1,.27)],w=[(0,.84),(.14,.98),(.3,.95),(.5,.94),(.78,1),(.93,.98),(1,.90)],
 cab=dict(y0=-.98,y1=1.72,h=1.19,wr=.60,rf=-.10,rr=.62,wb=.90,roof=[(-.98,.79),(-.10,1.14),(.22,1.19),(.55,1.165),(1.1,1.04),(1.72,.92)],pil=[(-.2,-.17),(.50,.62),(.95,1.72)]),
 door=(-.70,.52),hood=(-1.0,-1.9),seat=.02,seath=.36,plz=(.33,.58),ex=[.2,.34],lip=.012,arch=.035,doorz=.26,
 front=[('s','F',head(.50,.86,.53,.62,.045),'head'),('c','F',[(-.48,.22),(.48,.22),(.40,.44),(-.40,.44)],'black'),('s','F',[(.55,.22),(.84,.26),(.84,.42),(.60,.40)],'black'),('s','B',[(.30,.76),(.88,.77),(.88,.82),(.30,.82)],'tail'),('c','B',[(-.78,.29),(.78,.29),(.70,.48),(-.70,.48)],'black'),('s','L',[],'black')][:5],
 extra=[('box',(0,2.0,1.10),(1.62,.26,.025),'black',.008),('box',(.58,2.02,1.0),(.03,.14,.2),'black',.005),('box',(-.58,2.02,1.0),(.03,.14,.2),'black',.005),('box',(0,-2.06,.15),(1.12,.22,.02),'black',.006),('box',(.98,0,.16),(.05,1.7,.03),'black',.008),('box',(-.98,0,.16),(.05,1.7,.03),'black',.008)])
C['muscle']=dict(L=4.86,W=1.94,R=.35,ww=.27,rim='five',fo=.90,ro=1.10,belt=.92,nose=.10,tailr=.08,sweepF=.14,sweepR=.07,crown=.045,
 top=[(0,.74),(.05,.84),(.2,.93),(.36,.96),(.75,1.0),(.95,1.0),(1,.95)],sh=[(0,.72),(.06,.83),(.3,.90),(.5,.89),(.68,.97),(.95,.96),(1,.92)],bot=[(0,.27),(.08,.2),(.3,.18),(.8,.19),(1,.32)],w=[(0,.93),(.1,.99),(.3,.98),(.5,.96),(.75,1),(1,.93)],
 cab=dict(y0=-.72,y1=1.80,h=1.36,wr=.64,rf=-.10,rr=.80,roof=[(-.72,.93),(-.10,1.29),(.25,1.36),(.62,1.35),(1.0,1.26),(1.80,.98)],pil=[(-.2,-.16),(.62,.78),(1.05,1.80)]),
 door=(-.55,.66),hood=(-.78,-2.2),trunk=(1.84,2.32),seat=.20,plz=(.42,.56),ex=[.55],lip=.02,
 front=[('c','F',[(-.82,.58),(.82,.58),(.82,.78),(-.82,.78)],'black'),('s','F',[(.55+.11*math.cos(a/14*math.tau),.68+.085*math.sin(a/14*math.tau)) for a in range(14)],'head'),('c','F',[(-.6,.28),(.6,.28),(.56,.40),(-.56,.40)],'black'),('s','B',[(.30,.72),(.50,.72),(.50,.88),(.30,.88)],'tail'),('s','B',[(.54,.72),(.74,.72),(.74,.88),(.54,.88)],'tail'),('c','B',[(-.26,.70),(.26,.70),(.26,.90),(-.26,.90)],'black'),('c','T',[(-.16,-2.38),(-.16,-.85),(-.34,-.85),(-.34,-2.38)],'paint2'),('c','T',[(.16,-2.38),(.34,-2.38),(.34,-.85),(.16,-.85)],'paint2')],slats=[(-.4,.4,.6,.76,4)],slatm='black',
 extra=[('box',(0,-1.35,.99),(.62,.75,.07),'paint',.03),('box',(0,-1.71,1.0),(.5,.03,.045),'black',.005),('box',(0,2.27,1.05),(1.66,.16,.05),'paint',.02)])
C['suv']=dict(L=4.95,W=2.0,R=.385,ww=.26,rim='six',fo=.92,ro=.98,belt=1.12,nose=.13,tailr=.10,sweepF=.20,sweepR=.10,crown=.03,
 top=[(0,.86),(.04,.98),(.2,1.08),(.28,1.12),(.9,1.15),(1,1.10)],sh=[(0,.84),(.06,.96),(.3,1.05),(.5,1.08),(.9,1.12),(1,1.06)],bot=[(0,.36),(.08,.28),(.3,.26),(.8,.27),(1,.38)],w=[(0,.92),(.1,.99),(.3,1),(.8,1),(1,.94)],
 cab=dict(y0=-1.08,y1=2.36,h=1.80,wr=.74,rf=-.42,rr=2.06,roof=[(-1.08,1.08),(-.42,1.66),(0,1.79),(.9,1.81),(1.7,1.78),(2.06,1.73),(2.36,1.12)],pil=[(-.50,-.46),(.36,.46),(1.34,1.44),(2.10,2.36)],rear=1),
 door=(-.82,.41),door2=(.43,1.32),hood=(-1.12,-2.25),seat=-.05,plz=(.50,.84),ex=[.7],lip=.035,lipm='black',handle='chrome',
 front=[('s','F',head(.56,.90,.78,.92,.02),'head'),('c','F',[(-.50,.60),(.50,.60),(.50,.93),(-.50,.93)],'black'),('c','F',[(-.75,.36),(.75,.36),(.68,.52),(-.68,.52)],'black'),('s','B',[(.74,.78),(.93,.78),(.93,1.06),(.78,1.06)],'tail'),('c','B',[(-.75,.40),(.75,.40),(.72,.56),(-.72,.56)],'black')],slats=[(-.48,.48,.62,.91,4)],
 extra=[('tube',[(.66,-.1,1.77),(.66,0,1.82),(.66,1.7,1.82),(.66,1.8,1.76)],.018,'chrome'),('tube',[(-.66,-.1,1.77),(-.66,0,1.82),(-.66,1.7,1.82),(-.66,1.8,1.76)],.018,'chrome'),('box',(0,2.28,1.80),(1.3,.22,.035),'paint',.012)])
C['pickup']=dict(L=5.62,W=2.03,R=.405,ww=.27,rim='six',fo=.98,ro=1.20,belt=1.18,nose=.10,tailr=.06,sweepF=.14,sweepR=.04,crown=.02,
 top=[(0,.98),(.04,1.10),(.18,1.17),(.27,1.20),(.5,1.22),(.98,1.22),(1,1.2)],sh=[(0,.94),(.05,1.07),(.3,1.14),(.5,1.16),(.98,1.18),(1,1.16)],bot=[(0,.44),(.06,.36),(.3,.33),(.8,.35),(1,.46)],w=[(0,.94),(.08,.99),(.3,1),(.95,1),(1,.97)],
 cab=dict(y0=-1.28,y1=.98,h=1.90,wr=.74,rf=-.66,rr=.78,roof=[(-1.28,1.16),(-.66,1.76),(-.25,1.89),(.3,1.90),(.78,1.84),(.98,1.18)],pil=[(-.74,-.70),(.10,.20),(.74,.98)],rear=0),
 door=(-1.04,.15),door2=(.17,.80),hood=(-1.34,-2.6),seat=-.28,plz=(.56,.70),lip=.04,lipm='black',handle='chrome',bed=(1.10,2.70,.72),
 front=[('s','F',head(.66,.94,.84,1.02,.01),'head'),('c','F',[(-.62,.68),(.62,.68),(.62,1.05),(-.62,1.05)],'black'),('c','F',[(-.9,.42),(.9,.42),(.86,.60),(-.86,.60)],'chrome'),('s','B',[(.84,.82),(.97,.82),(.97,1.12),(.84,1.12)],'tail'),('c','B',[(-.92,.46),(.92,.46),(.92,.62),(-.92,.62)],'chrome')],slats=[(-.6,.6,.7,1.03,3)],
 extra=[('tube',[(.72,1.2,1.2),(.72,1.1,1.72),(.6,1.08,1.80),(-.6,1.08,1.80),(-.72,1.1,1.72),(-.72,1.2,1.2)],.035,'black')])
C['compact']=dict(L=3.92,W=1.75,R=.31,ww=.2,rim='split',fo=.76,ro=.62,belt=.96,nose=.22,tailr=.13,sweepF=.34,sweepR=.16,crown=.03,
 top=[(0,.68),(.05,.80),(.18,.94),(.25,.98),(.9,1.02),(1,.96)],sh=[(0,.64),(.08,.78),(.3,.90),(.6,.96),(.9,1.0),(1,.94)],bot=[(0,.27),(.1,.2),(.8,.2),(1,.32)],w=[(0,.84),(.15,.97),(.3,1),(.8,1),(1,.90)],
 cab=dict(y0=-1.06,y1=1.84,h=1.51,wr=.70,rf=-.42,rr=1.52,roof=[(-1.06,.94),(-.42,1.40),(0,1.50),(.6,1.52),(1.25,1.47),(1.52,1.42),(1.84,1.0)],pil=[(-.50,-.46),(.44,.52),(1.20,1.84)],rear=1),
 door=(-.78,.48),hood=(-1.08,-1.7),seat=-.0,plz=(.42,.74),ex=[.5],
 front=[('s','F',[(.60+.13*math.cos(a/14*math.tau),.70+.085*math.sin(a/14*math.tau)) for a in range(14)],'head'),('c','F',[(-.34,.60),(.34,.60),(.30,.68),(-.30,.68)],'black'),('c','F',[(-.50,.30),(.50,.30),(.44,.48),(-.44,.48)],'black'),('s','B',[(.62,.68),(.80,.68),(.80,.94),(.66,.94)],'tail'),('c','B',[(-.55,.34),(.55,.34),(.50,.46),(-.50,.46)],'black')],
 extra=[('box',(0,1.68,1.47),(1.1,.22,.03),'paint',.012)])
C['van']=dict(L=5.5,W=2.06,R=.36,ww=.23,rim='steel',fo=.92,ro=1.12,belt=1.22,nose=.14,tailr=.06,sweepF=.24,sweepR=.03,crown=.02,
 top=[(0,.95),(.04,1.08),(.13,1.22),(.18,1.28),(1,1.28)],sh=[(0,.9),(.06,1.05),(.2,1.18),(.4,1.24),(1,1.24)],bot=[(0,.34),(.08,.28),(.8,.3),(1,.36)],w=[(0,.90),(.1,.98),(.3,1),(1,.98)],
 cab=dict(y0=-2.0,y1=2.72,h=2.30,wr=.86,rf=-1.18,rr=2.6,wb=.965,roof=[(-2.0,1.16),(-1.18,2.06),(-.75,2.25),(0,2.30),(2.3,2.31),(2.68,2.27),(2.72,2.25)],pil=[(-1.26,-1.20),(-.30,2.72)],blind=-.3,blindr=1),
 door=(-1.48,-.28),hood=(-2.02,-2.5),seat=-.72,seath=.85,plz=(.52,.62),handle='black',
 front=[('s','F',head(.60,.90,.78,.98,.02),'head'),('c','F',[(-.52,.66),(.52,.66),(.50,.90),(-.50,.90)],'black'),('c','F',[(-.85,.34),(.85,.34),(.82,.54),(-.82,.54)],'black'),('s','B',[(.88,.80),(.98,.80),(.98,1.15),(.88,1.15)],'tail'),('c','B',[(-.9,.36),(.9,.36),(.9,.5),(-.9,.5)],'black')],slats=[(-.5,.5,.68,.88,3)],slatm='black')
import copy
pol=copy.deepcopy(C['sedan']); pol.update(rim='steel',extra=[('box',(0,.28,1.475),(1.05,.30,.04),'black',.01),('box',(.30,.28,1.53),(.46,.26,.10),'red',.035),('box',(-.30,.28,1.53),(.46,.26,.10),'blue',.035),('box',(0,.28,1.53),(.14,.25,.09),'chrome',.02),('tube',[(.50,-2.36,.30),(.50,-2.52,.42),(.50,-2.50,.80)],.028,'black'),('tube',[(-.50,-2.36,.30),(-.50,-2.52,.42),(-.50,-2.50,.80)],.028,'black'),('tube',[(-.62,-2.50,.64),(.62,-2.50,.64)],.028,'black'),('tube',[(-.62,-2.51,.44),(.62,-2.51,.44)],.028,'black')]); C['police']=pol
tx=copy.deepcopy(C['sedan']); tx.update(rim='split',extra=[('box',(0,.30,1.52),(.62,.24,.16),'plate',.03),('box',(0,.30,1.45),(.7,.28,.03),'black',.008)]); C['taxi']=tx
for n,p in C.items():
    if ONLY and n not in ONLY: continue
    build(n,p)
if PREV:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    names=[n for n in C if not ONLY or n in ONLY]
    cols=[(.35,.02,.02),(.8,.22,.0),(.01,.05,.2),(.03,.03,.035),(.3,.32,.34),(.05,.3,.3),(.8,.8,.8),(.02,.02,.025),(.85,.5,.02)]
    for i,n in enumerate(names):
        bpy.ops.import_scene.gltf(filepath=f'{OUT}/{n}.glb'); r=[o for o in bpy.context.selected_objects if o.parent is None][0]
        r.rotation_mode='XYZ'; r.rotation_euler=(0,0,math.radians(-38 if (i%2==0) else 142)); r.location=((i%3)*6.2,(i//3)*6.4,0)
        for o in bpy.context.selected_objects:
            if o.name.startswith('lod'): o.hide_render=True
            if o.type=='MESH':
                for s in o.material_slots:
                    if s.material.name.split('.')[0]=='paint': s.material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*cols[i%9],1)
    nrow=(len(names)+2)//3; bpy.ops.mesh.primitive_plane_add(size=200); m=bpy.data.materials.new('g'); m.use_nodes=True; bpy.context.object.data.materials.append(m); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.35,.35,.36,1)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.6,.75,1,1); bg.inputs[1].default_value=.9
    s=bpy.data.lights.new('s','SUN'); s.energy=3.5; s.angle=.03; so=bpy.data.objects.new('s',s); sc.collection.objects.link(so); so.rotation_euler=(.7,.35,.3)
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; tgt=Vector((min(len(names)-1,2)*3.1,(nrow-1)*3.2,.5)); co.location=tgt+Vector((0,-13-4*nrow,6+3*nrow)); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); c.lens=50 if len(names)>1 else 90
    sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.render.resolution_x=1500; sc.render.resolution_y=950; sc.view_settings.view_transform='AgX'; sc.render.filepath=PREV; bpy.ops.render.render(write_still=True)
