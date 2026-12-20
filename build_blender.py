"""DUNE 360 — editable Blender 4.x turntable scene.
Run: blender -b --python build_blender.py
Optional render: DUNE_RENDER=1 blender -b --python build_blender.py
This is a prototype: the actual CNC groove DXF is NOT available in the repo.
"""
import bpy, math, os, json
from mathutils import Vector
from math import pi
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "output")
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, 360
scene.view_settings.view_transform = "AgX"
world = bpy.data.worlds.new("DUNE Studio World")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(0.65,0.66,0.64,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.5

def material(name,color,roughness=0.87):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value=(*color,1)
    bsdf.inputs["Roughness"].default_value=roughness
    return mat

felt=material("Recycled PET felt - provisional teal", (0.052,0.35,0.29),0.92)
textile=material("Integrated recycled polyester textile flap",(0.035,0.27,0.23),0.94)
velcro=material("Hidden low-profile hook and loop",(0.025,0.18,0.16),0.95)
groove=material("Temporary pattern guide - NOT actual machined groove",(0.018,0.215,0.17),0.95)
studio=material("Flat warm studio background",(0.78,0.77,0.74),0.95)

def cube(name,position,dimensions,mat,parent=None,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=position)
    obj=bpy.context.object; obj.name=name
    obj.dimensions=dimensions
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    obj.data.materials.append(mat)
    if parent:
        world_matrix=obj.matrix_world.copy()
        obj.parent=parent
        obj.matrix_world=world_matrix
    if bevel:
        mod=obj.modifiers.new("Microscopic soft edges","BEVEL")
        mod.width=bevel;mod.segments=2
        obj.modifiers.new("Weighted normal","WEIGHTED_NORMAL")
    return obj

def curve(name,coords,mat,parent=None):
    cu=bpy.data.curves.new(name,"CURVE");cu.dimensions="3D"
    cu.bevel_depth=.0004;cu.bevel_resolution=2
    sp=cu.splines.new("POLY");sp.points.add(len(coords)-1)
    for item,co in zip(sp.points,coords):item.co=(*co,1)
    ob=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    if parent:ob.parent=parent
    return ob

# Geometry: three independent rectangular 450 x 500 x 15.5 mm modules.
W,H,T=.450,.500,.0155
# Global open-width pattern coordinates, NOT original DXF.
pattern_file=os.path.join(ROOT,"assets","pattern.json")
if os.path.exists(pattern_file):
    with open(pattern_file,encoding="utf-8") as f: raw=json.load(f)
    source_contours=raw.get("contours",[])
    print("DXF contour data available; visualized as guides only, not CNC mesh")
else:
    source_contours=[]
    print("WARNING: missing DXF. Pattern will use non-authoritative placeholder guides.")

panel_roots=[]
for n in range(3):
    root=bpy.data.objects.new("PANEL_%s_ROOT" % ("ABC"[n]),None)
    bpy.context.collection.objects.link(root)
    panel_roots.append(root)
    # Center / left / right, configured to form a shallow U around the interior.
    if n==0: pivot=(0,0,0); angle=0; loc_x=0
    elif n==1: pivot=(-W/2,0,0); angle=math.radians(-38); loc_x=-W/2
    else: pivot=(W/2,0,0); angle=math.radians(38); loc_x=W/2
    root.location=pivot
    root.rotation_euler.z=angle
    panel=cube("PET_FELT_PANEL_%s"%"ABC"[n],(loc_x,0,H/2),(W,T,H),felt,bevel=.0007)
    # Anchor all generated objects to panel roots with their local coordinates.
    panel.parent=root
    # Parent assignment is after creation; local coords become independent of world transform.
    panel.matrix_parent_inverse.identity()
    # full-height flap on right, receiver on left, on plain inner face (+Y).
    right=loc_x+W/2;left=loc_x-W/2
    for name,coords,size,mat in (
        ("TEXTILE_FLAP",(right+.012,T/2+.001,H/2),(.026,.0007,H),textile),
        ("RECEIVER",(left+.011,T/2+.001,H/2),(.019,.00055,H-.034),velcro),
        ("SNAP_COVER",(right+.02,T/2+.002,H/2),(.010,.0004,H),textile)):
        o=cube(name+"_%s"%"ABC"[n],coords,size,mat)
        o.parent=root
        o.matrix_parent_inverse.identity()
    # This model does not claim snap hardware geometry/retention is validated.
    # The pattern is shown ONLY on the OUTSIDE -Y, never the user-facing +Y.
    master_index=(1,0,2)[n]
    if source_contours:
        for k,loop in enumerate(source_contours):
            # Contours are bounded to a single source panel, not necessarily groove centerlines.
            # Display guides on each panel so original spline shapes remain inspectable.
            coords=[(loc_x-W/2+pt[0]/1000,-T/2-.0002,pt[1]/1000) for pt in loop
                    if 0<=pt[0]<=450 and 0<=pt[1]<=500]
            if len(coords)>1:curve("DXF_CONTOUR_GUIDE_%s_%02d"%("ABC"[n],k),coords,groove,root)
    else:
        for k in range(-14,17):
            coords=[]
            for j in range(140):
                x=450*j/139
                gx=master_index*450+x
                z=220+k*24+75*math.sin(pi*gx/1450+.25)+35*math.sin(2*pi*gx/1800+1)
                if 0<=z<=500:coords.append((loc_x-W/2+x/1000,-T/2-.0003,z/1000))
            if len(coords)>2:curve("PLACEHOLDER_PATTERN_%s_%02d"%("ABC"[n],k),coords,groove,root)
cube("Flat studio floor",(0,0,-.025),(60,60,.05),studio)
def area(name,loc,power,scale,rgb):
    data=bpy.data.lights.new(name,"AREA")
    data.energy=power;data.shape="DISK";data.size=scale;data.color=rgb
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj)
    obj.location=loc
    vec=Vector((0,0,.25))-obj.location
    obj.rotation_euler=vec.to_track_quat("-Z","Y").to_euler()
area("KEY - warm softbox",(-1.5,-1.7,1.8),700,2.1,(1,.92,.83))
area("FILL - neutral",(1.4,-.8,1.4),400,2.0,(.86,.92,1))
area("RIM - separation",(1.1,1.2,1.5),640,1.5,(1,.94,.82))
area("BACK - groove readability",(-1.3,1.2,1.3),310,1.5,(.93,1,1))
pivot=bpy.data.objects.new("360_ORBIT_CONTROL",None)
bpy.context.collection.objects.link(pivot)
pivot.location=(0,.08,.23)
camdata=bpy.data.cameras.new("Portrait turntable camera")
cam=bpy.data.objects.new("CAMERA_360",camdata)
bpy.context.collection.objects.link(cam)
cam.parent=pivot
cam.location=(0,-1.95,.55)
cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat("-Z","Y").to_euler()
camdata.type="ORTHO";camdata.ortho_scale=1.16
scene.camera=cam
pivot.rotation_euler.z=0
pivot.keyframe_insert(data_path="rotation_euler",frame=1)
pivot.rotation_euler.z=2*pi
pivot.keyframe_insert(data_path="rotation_euler",frame=361)
for fc in pivot.animation_data.action.fcurves:
    for key in fc.keyframe_points:key.interpolation="LINEAR"
scene.frame_set(1)
save=os.path.join(OUT,"DUNE_360_Turntable.blend")
bpy.ops.wm.save_as_mainfile(filepath=save)
print("Saved:",save)
if os.environ.get("DUNE_RENDER","0")=="1":
    scene.render.filepath=os.path.join(OUT,"frames","dune_")
    os.makedirs(os.path.dirname(scene.render.filepath),exist_ok=True)
    bpy.ops.render.render(animation=True)
