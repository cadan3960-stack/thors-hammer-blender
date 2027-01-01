import numpy as np, bpy
from skimage.measure import marching_cubes
def lin(h): h=h.lstrip('#'); c=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def ell(c,r):
    c,r=np.array(c,float),np.array(r,float)
    def f(p): q=(p-c)/r; k=np.linalg.norm(q,axis=-1); g=np.linalg.norm(q/r,axis=-1); return k*(k-1)/np.maximum(g,1e-6)
    return f
def cap(a,b,ra,rb=None):
    a,b=np.array(a,float),np.array(b,float); rb=ra if rb is None else rb; d=b-a; L=d@d
    def f(p): h=np.clip(((p-a)@d)/L,0,1); return np.linalg.norm(p-a-h[...,None]*d,axis=-1)-(ra+(rb-ra)*h)
    return f
def chain(P,R): return U(*[cap(P[i],P[i+1],R[i],R[i+1]) for i in range(len(P)-1)],k=.02)
def tor(c,R,r,ax=2,sc=(1,1,1)):
    c=np.array(c,float)
    def f(p): q=(p-c)/np.array(sc); o=[i for i in range(3) if i!=ax]; return np.hypot(np.hypot(q[...,o[0]],q[...,o[1]])-R,q[...,ax])-r
    return f
def box(c,h,r=.03):
    c,h=np.array(c,float),np.array(h,float)
    def f(p): q=np.abs(p-c)-h+r; return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
    return f
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def U(*F,k=.05):
    def f(p):
        d=F[0](p)
        for g in F[1:]: d=smin(d,g(p),k)
        return d
    return f
def Sub(a,b,k=.03): return lambda p:-smin(-a(p),b(p),k)
def And(a,b,k=.02): return lambda p:-smin(-a(p),-b(p),k)
def off(a,o): return lambda p:a(p)-o
def half(ax,v,s=1): return lambda p:s*(p[...,ax]-v)
MATS={}
def mat(name,rough=.5,sheen=0,coat=0,metal=0,col=None,emit=0):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Sheen Weight'].default_value=sheen
    if col is None: a=n.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; n.links.new(a.outputs[0],b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value=(*lin(col),1)
        if emit: b.inputs['Emission Color'].default_value=(*lin(col),1); b.inputs['Emission Strength'].default_value=emit
    MATS[name]=m; return m
def mesh(name,f,lo,hi,res,col,m,par=None,disp=None):
    """sculpt a field into a smooth mesh. col: hex or function(points)->rgb(linear)"""
    lo,hi=np.array(lo,float),np.array(hi,float); s=(hi-lo).max()/res; n=np.ceil((hi-lo)/s).astype(int)+1; A=[lo[i]+np.arange(n[i])*s for i in range(3)]; P=np.stack(np.meshgrid(*A,indexing='ij'),-1)
    g=(lambda p:f(p)-disp(p)) if disp else f; D=g(P); V,F,_,_=marching_cubes(D,0,spacing=(s,)*3); V=V+lo
    e=s*.5
    for _ in range(2): # pull vertices exactly onto the surface, gives clean shading
        G=np.stack([g(V+np.eye(3)[i]*e)-g(V-np.eye(3)[i]*e) for i in range(3)],-1); G/=np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-9); V=V-G*np.clip(g(V),-s,s)[:,None]
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); F=F[:,::-1]; me.loops.add(len(F)*3); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32)); me.update(calc_edges=True); me.validate()
    a=V[me.polygons[0].vertices[0]]; nn=np.array(me.polygons[0].normal)
    if nn@G[me.polygons[0].vertices[0]]<0: me.flip_normals()
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); C=np.tile(lin(col),(len(V),1)) if isinstance(col,str) else col(V); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[np.clip(C,0,1),np.ones(len(V))].ravel().astype(np.float32)); me.materials.append(m)
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if par: o.parent=par
    return o
def paint(base,*spots):
    """base hex + soft coloured spots (centre, radius, hex, strength) or (mask function, hex)"""
    def f(p):
        C=np.tile(lin(base),(len(p),1))
        for s in spots:
            if callable(s[0]): w=np.clip(s[0](p),0,1)[:,None]; C=C*(1-w)+lin(s[1])*w
            else: r=np.array(s[1],float); w=(np.exp(-(((p-np.array(s[0]))/r)**2).sum(1))*s[3])[:,None]; C=C*(1-w)+lin(s[2])*w
        return C
    return f
