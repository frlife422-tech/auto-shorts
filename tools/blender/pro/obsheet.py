"""Close-ups of the hand objects with their Portuguese names, soft studio light, medium lens.
python3 obsheet.py out.jpg cols object|@group ...   (env W tile px, SPP samples, THREADS)"""
import sys,os,math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, objects
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; out,cols=sys.argv[1],int(sys.argv[2]); N=[k for n in sys.argv[3:] for k in ([q for q,o in objects.OB.items() if o['group']==n[1:]] if n[0]=='@' else [n])]
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.68,.78,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
def area(p,e,s,c): L=bpy.data.lights.new('a','AREA'); L.energy=e; L.size=s; L.color=c; o=bpy.data.objects.new('a',L); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler(); return o
K=area((-.9,-1.1,1.3),26,.5,(1,.95,.88)); area((1.3,-.5,.5),7,.7,(.8,.9,1)); area((.4,1.3,1.1),20,.4,(1,1,1))
m=bpy.data.materials.new('bg'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.10,.21,.30,1); bpy.ops.mesh.primitive_plane_add(size=40); fl=bpy.context.object; fl.data.materials.append(m)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.lens=75; c.data.clip_start=.01; c.data.shift_y=-.05
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SPP','24')); sc.cycles.use_denoising=True; W=int(os.environ.get('W','420')); sc.render.resolution_x=W; sc.render.resolution_y=W; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('THREADS','4')); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.frame_set(int(os.environ.get('F','70')))
F=ImageFont.truetype(os.path.dirname(os.path.abspath(__file__))+'/../../../assets/fonts/InterDisplay-Black.otf',W//17); S=Image.new('RGB',(cols*W,-(-len(N)//cols)*W),(16,19,26)); D=ImageDraw.Draw(S)
for i,n in enumerate(N):
    o=objects.make(n); bpy.context.view_layer.update(); B=[Vector(v.co) for v in o.data.vertices]; lo=Vector([min(v[k] for v in B) for k in range(3)]); hi=Vector([max(v[k] for v in B) for k in range(3)]); mid=(lo+hi)/2; r=max((v-mid).length for v in B); fl.location.z=lo.z-.001
    back=objects.OB[n]['grip'] in ('plate',) or objects.OB[n]['group']=='tela' and n not in('laptop','megaphone','microphone','headphones') or n=='mug'; import inspect; turn=.10 if '.wrap(' in inspect.getsource(objects.OB[n]['fn']) else 3.0 if n in ('knife','fork','spoon') else .45; d=Vector((turn*(-1 if back else 1),.95 if back else -.95,1.35 if turn>1 else .62 if objects.OB[n]['group']=='bebida' else .42)).normalized()
    f=1/r*.13; K.data.energy=26/f**2; d2=d*r*5.3; c.location=mid+d2; c.rotation_euler=(-d2).to_track_quat('-Z','Y').to_euler()
    for L,p in zip([x for x in sc.objects if x.type=='LIGHT'],((-.9,-1.1,1.3),(1.3,-.5,.5),(.4,1.3,1.1))): q=Vector(p); q.y*=-1 if back else 1; q.x*=-1 if back else 1; L.location=mid+q*r*6; L.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler(); L.data.size=.6*r*6; L.data.energy=[26,7,20][[x for x in sc.objects if x.type=='LIGHT'].index(L)]*(r*6)**2
    sc.render.filepath=out+'.png'; bpy.ops.render.render(write_still=True); S.paste(Image.open(out+'.png').convert('RGB'),((i%cols)*W,(i//cols)*W)); t=objects.OB[n]['pt'].upper(); x,y=(i%cols)*W,(i//cols)*W; g=F
    while g.getlength(t)>W-44: g=ImageFont.truetype(F.path,g.size-1)
    b=D.textbbox((x+22,y+W-22),t,font=g,anchor='ls'); D.rounded_rectangle((b[0]-10,b[1]-8,b[2]+10,b[3]+8),9,fill=(16,19,26)); D.text((x+22,y+W-22),t,font=g,anchor='ls',fill='white'); bpy.data.objects.remove(o)
S.save(out,quality=90)
