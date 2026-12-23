"""Bake the crowd set from the read-only art master. Blender 5.3."""
import bpy, sys, os, numpy as np
from math import sin, cos, tau, pi, radians, sqrt
from mathutils import Vector as V, Matrix as M, Euler
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
out=here.parent
name=sys.argv[-1]
big=name=='tower-breaker'
assert big or name=='surfer'
bpy.ops.wm.open_mainfile(filepath=str(out.parent/(name+'.blend')))
scene=bpy.context.scene
arm=bpy.data.objects[name]
body=bpy.data.objects['Knuckles' if big else 'Kip']
arm.animation_data_clear()
for action in list(bpy.data.actions): bpy.data.actions.remove(action)
scene.render.fps=30
scene.render.fps_base=1
scene.frame_start=1
scene.frame_end=21 if big else 19
I=M.Identity(3)
def R(x=0,y=0,z=0):return Euler(tuple(map(radians,(x,y,z)))).to_matrix()
def transform(rot,p):
    m=rot.to_4x4()
    m.translation=p
    return m
center=V((.634,-.271,1.074))
if not big:
    board=bpy.data.objects['Riptide | 6 ft']
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    b=arm.data.edit_bones.new('board')
    b.head=center
    b.tail=center+V((0,0,.4))
    b.parent=arm.data.edit_bones['root']
    bpy.ops.object.mode_set(mode='OBJECT')
    board.vertex_groups['hand.L'].name='board'
    # Keep LOD0 as one skinned section with the original vertices, weights and UVs.
    bpy.ops.object.select_all(action='DESELECT')
    board.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active=body
    bpy.ops.object.join()
body.name=name+'_LOD0'
bones=arm.data.bones
rest={b.name:b.head_local.copy() for b in bones}
basis={b.name:b.matrix_local.to_3x3() for b in bones}
P=arm.pose.bones
for p in P:
    p.matrix_basis=M.Identity(4)
    p.rotation_mode='QUATERNION'
# Rigid extrema suffice for floor placement. Blended vertices lie inside the limbs.
cloud={}
for g in body.vertex_groups:
    vs=[(*v.co,1) for v in body.data.vertices if any(w.group==g.index and w.weight>.99 for w in v.groups)]
    if vs:cloud[g.name]=np.array(vs,dtype=np.float32)
def curve(t,*keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<=b:
            u=max(0,(t-a)/(b-a))
            return x+(y-x)*u*u*(3-2*u)
    return keys[-1][1]
def at(n):return pose[bones[n].parent.name]@rest[n]
def place(n,r,p=None):
    pose[n]=transform(r,(at(n) if p is None else p)-r@rest[n])
def bend(n,r):place(n,pose[bones[n].parent.name].to_3x3()@r)
def limb(s,goal,sole=I,pole=None,arm_chain=False):
    # Two-link IK. Knees point forward and the board elbow bends down and out.
    a,b,c=[n+s for n in (('upperarm','forearm','hand') if arm_chain else ('thigh','calf','foot'))]
    d=goal-at(a)
    u,v=rest[b]-rest[a],rest[c]-rest[b]
    l=min(d.length,u.length+v.length-.00002)
    n=d.normalized()
    h=(u.length_squared-v.length_squared+l*l)/(2*l)
    k=pole if pole is not None else V((.23 if s=='.L' else -.23,-1,0))
    knee=n*h+(k-n*k.dot(n)).normalized()*sqrt(max(0,u.length_squared-h*h))
    place(a,u.rotation_difference(knee).to_matrix())
    place(b,v.rotation_difference(n*l-knee).to_matrix())
    place(c,sole)
def arm_pose(s,upper,lower,hand=None):
    bend('upperarm'+s,R(*upper))
    bend('forearm'+s,R(*lower))
    if hand is None:bend('hand'+s,I)
    else:place('hand'+s,hand)
def make(clip,t,N):
    global pose
    pose={'root':M.Identity(4)}
    phase=tau*t/N
    a=sin(phase)
    b=cos(phase)
    pitch=roll=turn=jump=0
    offset=V((0,0,0))
    board_free=None
    # Work upright around the pelvis, then rotate the entire silhouette for falls.
    hip=V((0,0,-.065))
    waist=I
    spine=R(3)
    chest=R(2)
    head=R(-4, -5 if big else 6)
    left=((-8,-5,0),(-12,0,0),None) if big else ((0,-4,0),(0,0,0),I)
    right=((-8,5,0),(-12,0,0),None) if big else ((-8,4,0),(0,0,0),None)
    feet={}
    sides=[('.L',1),('.R',-1)]
    for s,j in sides:feet[s]=(rest['foot'+s].copy(),)
    if clip in ('Run','Hit'):
        period=20 if big else 18
        span=6 if big else 5
        p=tau*(t-span/2)/period
        drive=-sin(p)
        bob=sin(p)**2
        flinch=curve(t,(0,0),(2,1),(5,.68),(N-2,-.16),(N,0)) if clip=='Hit' else 0
        hip=V(((.055 if big else .029)*cos(p),0,(-.144+.126*bob if big else -.155+.123*bob)))
        waist=R(0,-3*cos(p),-5*drive)
        spine=R((8 if big else 10)+3*bob-17*flinch,-4*cos(p)+8*flinch,6*drive)
        chest=R(4-14*flinch,1,(-13 if big else -11)*drive+19*flinch)
        head=R(-9+4*sin(2*p-.9)-12*flinch,(-6 if big else 6)+6*cos(p-.5),10*drive-13*flinch)
        for s,j in sides:
            u=(t+(0 if j==1 else period/2))%period
            q=max(0,(u-span)/(period-span))
            v=(3.4 if big else 4)/30
            y=(u-span/2)*v if u<=span else span*v*.5*cos(pi*q)+(.128 if big else .14)*sin(tau*q)
            lift=(.32 if big else .34)*sin(pi*q)**1.2*(1+.32*sin(tau*q))
            footpitch=(39 if big else 54)*sin(pi*q)**1.35*(1+.44*sin(tau*q))-10*sin(pi*q)**2*max(0,-sin(tau*q))
            feet[s]=(V((j*(.46 if big else .169),y,rest['foot'+s].z+lift)),R(footpitch))
        if big:
            for s,j in sides:
                swing=drive*j
                pack=((-5+32*swing-24*flinch,-j*(7+22*flinch),0),(-18+14*swing-14*flinch,0,0),None)
                if j==1:left=pack
                else:right=pack
        else:
            right=((-10-42*drive-45*flinch,10+13*flinch,0),(9-17*drive,0,0),None)
            left=((12*drive-12*flinch,-21-12*flinch,0),(-32+5*drive,0,0),R(-7+9*drive-23*flinch,1+3*cos(p-.3),-4*drive))
    elif clip=='Idle':
        look=curve(t,(0,0),(9,0),(14,-32),(27,-29),(33,31),(49,27),(56,0),(N,0))
        tap=sin(pi*min(1,max(0,(t-11)/20))*3)**2
        hip=V((.049*a,0,-.078+.018*sin(phase*3)-.022*tap))
        spine=R(5+3*sin(phase*3),4*a,look*.28)
        chest=R(2+5*tap,0,look*.18)
        head=R(-6+5*sin(phase*3-.8),-6*b if big else 9*b,look)
        # Heel tap around the ball of the foot.
        ang=R(15*tap)
        ankle=rest['foot.R']
        pivot=V((ankle.x,-.39 if big else -.246,0))
        feet['.R']=(pivot+ang@(ankle-pivot),ang)
        if big:
            left=((-7,-5,0),(-14-18*tap,0,0),None)
            right=((-8-13*tap,6,0),(-18+8*b,0,0),None)
        else:
            left=((4*a,-6,0),(3*b,0,0),R(6*a,4*b,look*.25))
            right=((-10-14*tap,5+6*a,0),(11*b,0,-9*tap),None)
    elif clip=='Attack':
        # The breaker meets the wall a frame before the low point of the smash.
        hit=25 if big else 20
        pull=curve(t,(0,0),(hit-11,.88),(hit-5,1),(hit,0))
        slam=curve(t,(0,0),(hit-5,0),(hit,1),(hit+2,1),(hit+6,.68),(hit+10,.8),(N,0))
        bounce=curve(t,(0,0),(hit,0),(hit+3,1),(hit+8,0))
        hip=V((0 if big else .075*pull-.039*slam,.054*pull-.075*slam,-.062+.034*pull-.12*slam+.028*bounce))
        spine=R(4-16*pull+16*slam,0,14*pull-14*slam if not big else 0)
        chest=R(2-8*pull+11*slam,0,21*pull-19*slam if not big else 0)
        head=R(-3+16*pull-11*slam+11*bounce,7*pull,24*slam-30*pull if not big else 0)
        if big:
            # Both fists drawn above the shoulders and driven down together.
            for s,j in sides:
                pack=((-8-126*pull-52*slam+8*bounce,-j*(6+16*pull),-j*17*slam),(-12-5*pull+26*slam,0,0),None)
                if j==1:left=pack
                else:right=pack
        else:
            right=((-9-28*pull+50*slam,7+32*slam,12*pull),(17*pull+19*slam,0,0),None)
    elif clip=='Cheer':
        prep=curve(t,(0,0),(5,1),(10,0),(19,0),(22,.85),(27,0),(N,0))
        pump=curve(t,(0,0),(5,-.15),(10,1),(17,.88),(23,.15),(28,.65),(N,0))
        jump=(.25 if big else .38)*max(0,1-((t-14)/6)**2)
        hip.z=-.059-.138*prep+.04*pump
        spine=R(3+14*prep-12*pump,6*a,11*a)
        head=R(-6-12*pump,9*b,-8*a)
        if big:
            left=((-6-123*pump,-8-29*pump,0),(-17,0,0),None)
            right=((-6-137*pump,8+24*pump,0),(-14,0,0),None)
        for s,j in sides:
            feet[s]=(rest['foot'+s]+V((j*.074*jump,.59*jump,.37*jump)),R(57*jump))
    elif clip=='Ride':
        lean=sin(phase+.4)
        hip=V((.071*a,.05*a,-.188+.051*b))
        spine=R(11-8*b,13*lean,-21)
        chest=R(2,7*lean,-11+14*a)
        head=R(-15+8*cos(2*phase),-13*lean,23+11*b)
        left=((12-28*b,-70+20*a,0),(33,0,0),None)
        right=((22+21*b,72+23*a,0),(39,0,0),None)
        for s,j in sides:
            feet[s]=(R(0,0,-35)@V((j*.31,.063,.117)),R(0,0,-35),R(0,0,-35)@V((j*.49,-1,0)))
        board_free=(V((0,0,-.04)),R(0,0,-35)@R(-90)@R(0,90)@R(0,-10.19865))
        pitch,roll,turn=5*b,9*a,8*b
        jump=.054+.054*sin(2*phase)
    elif clip in ('Slide','GetUp'):
        get=clip=='GetUp'
        if get:a,b=0,1
        tuck=curve(t,(0,0),(5,1),(9,.86),(13,.52),(18,0)) if get else 0
        up=curve(t,(0,0),(4,-.09),(12,1),(15,1.07),(18,1)) if get else 0
        down=1-up
        pitch=(-87+3*a)*down
        roll=6*a*down
        spine=R(3+10*down+19*tuck,0,0)
        chest=R(3+4*down+13*tuck)
        head=R(-4+23*down+7*tuck,7*b,9*a)
        hip.z=-.067-.156*tuck
        for s,j in sides:
            f=rest['foot'+s]+V((j*.095*down,-(.19+.09*j*b)*down-.085*tuck,(.125+.095*j*a)*down+.21*tuck*down))
            feet[s]=(f,R((25+16*j*a)*down))
        if big:
            right=((-7-45*down+20*a*down,6+45*down,0),(13*down,0,0),None)
            left=((-6-31*down,-8-25*down,0),(-9*down,0,0),None)
    else:
        # Springboard backflip, sideways pinwheel and a nose-first pratfall.
        A=clip=='Wipeout_A'
        B=clip=='Wipeout_B'
        crouch=curve(t,(0,0),(3,1),(6,0))
        fly=curve(t,(0,0),(4,0),(9,1),(N-5,.87),(N,.74))
        spread=sin(2*phase)*fly
        hip.z=-.08-.143*crouch
        apex=1.36 if big else 1.12
        jump=apex*max(0,1-((t-15)/11)**2)+.23*max(0,1-((t-29)/3)**2)
        if A:
            pitch=curve(t,(0,0),(3,14),(10,-82),(18,-276),(26,-436),(30,-452),(N,-433))
            turn=32*fly
        elif B:
            roll=curve(t,(0,0),(3,16),(14,-163),(26,-278),(30,-256),(N,-271))
            turn=curve(t,(0,0),(18,-64),(N,-26))
            pitch=-29*fly
        else:
            pitch=curve(t,(0,0),(5,-25),(12,32),(23,97),(29,76),(N,91))
            turn=curve(t,(0,0),(19,332),(N,392))
            jump*=.66
        spine=R(4+18*crouch+16*spread,12*spread,16*spread)
        head=R(-4+22*spread,12*b,-15*fly)
        for s,j in sides:
            feet[s]=(rest['foot'+s]+V((j*(.11 if A else .23)*fly,(-.18+.32*j*b)*fly,(.22+j*.11*a)*fly)),R(45*fly))
        left=((-9-91*fly+36*spread,-7-44*fly,0),(23*fly,0,0),None if big else R(-24*fly,15*fly))
        right=((-8-85*fly-54*spread,6+48*fly,0),(12*fly,0,0),None)
    pivot=rest['pelvis']+hip
    place('pelvis',waist,pivot)
    bend('spine',spine)
    bend('chest',chest)
    bend('neck',I)
    bend('head',head)
    for s,j in sides:
        bend('clavicle'+s,I)
        arm_pose(s,*(left if j==1 else right))
        if clip=='Cheer' and not big:
            lift=max(0,pump)
            place('upperarm'+s,R(-5-10*lift,-j*(7+69*lift),0))
            place('forearm'+s,R((-3-69*lift) if j==1 else -18*lift,-j*10*lift,0))
            place('hand'+s,R(-6*lift,j*3*lift,0))
        if clip=='Slide' or clip=='GetUp':
            if not big and j==-1:
                place('upperarm'+s,R(-5-52*down,9+50*down,0))
                place('forearm'+s,R(16*down,18*down,0))
                place('hand'+s,R(9*down,10*down,0))
        limb(s,*feet[s])
    if not big and clip=='Attack':
        wrist=V((.41+.16*pull+.049*slam,-.27+.5*pull-.596*slam,.91+.535*pull+.034*slam-.056*bounce))
        limb('.L',wrist,R(-42*pull+88*slam-8*bounce,-9*slam,-15*slam),
             V((-.32,.32,-1)),True)
    if not big and clip in ('Slide','GetUp'):
        wrist=V((.405+.216*down+.142*tuck,-.26-.09*down,.95+.069*down+.11*tuck))
        limb('.L',wrist,R(-8*down-15*tuck,2*down,2*a),V((.65,.3,-1)),True)
    if not big:
        pose['board']=pose['hand.L'].copy()
        if board_free:place('board',board_free[1],board_free[0])
    world=R(pitch,roll,turn)
    orientation=transform(world,pivot-world@pivot)
    for n in pose:
        if n!='root':pose[n]=orientation@pose[n]
    floor=min((points@np.array(pose[n][2],dtype=np.float32)).min() for n,points in cloud.items())
    offset.z=jump-float(floor)
    if clip in ('Run','Hit'):
        offset.z=max(0,-float(floor))
    for n in pose:
        if n!='root':pose[n].translation+=offset
    if clip.startswith('Wipeout') and 4<t<26:
        # Keep an unbroken ballistic arc through the tumbling poses.
        u=(t-4)/22
        arc=(.76 if big else .57)+(1.85 if big else (1.56 if A or B else 1.07))*4*u*(1-u)-(.35*u*u if A else 0)
        shift=max(-jump,arc-(pose['pelvis']@rest['pelvis']).z)
        for n in pose:
            if n!='root':pose[n].translation.z+=shift
    if clip.startswith('Wipeout') and not big and t>=5:
        if t==5:release[:]=[pose['board'].copy()]
        m=release[0]
        u=(t-5)/(N-5)
        spin=R(390*u,170*u,80*u) if A else R(110*u,-475*u,210*u) if B else R(86*u,10*u,610*u)
        pos=(m@center).lerp(V((1.8,-.41,.96)),u)+V((1.06*sin(pi*u),0,6.6*u*(1-u)))
        place('board',spin@m.to_3x3(),pos)
        z=float((cloud['board']@np.array(pose['board'][2],dtype=np.float32)).min())
        if z<0:pose['board'].translation.z-=z
    return pose
release=[]
clips={'Run':20 if big else 18,'Idle':66,'Attack':54 if big else 45,'Hit':10 if big else 9,'Slide':24,'GetUp':18,'Cheer':36,'Wipeout_A':36,'Wipeout_B':39}
if not big:clips.update(Ride=42,Wipeout_C=42)
for clip,N in clips.items():
    action=bpy.data.actions.new(clip)
    action.use_fake_user=True
    arm.animation_data_create().action=action
    previous={}
    for t in range(N+1):
        matrices=make(clip,t,N)
        for n,m in matrices.items():
            if n=='root':continue
            p=P[n]
            local=matrices[p.parent.name].inverted()@m
            q=(basis[n].transposed()@local.to_3x3()@basis[n]).to_quaternion()
            if n in previous and previous[n].dot(q)<0:q.negate()
            previous[n]=q
            p.rotation_quaternion=q
            p.keyframe_insert('rotation_quaternion',frame=t+1)
            if n in ('pelvis','board'):
                p.location=basis[n].transposed()@(local@rest[n]-rest[n])
                p.keyframe_insert('location',frame=t+1)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
    print(clip,action.frame_range[:],flush=True)
arm.animation_data.action=bpy.data.actions['Run']
scene.frame_set(1)
from detail import levels
levels(body,name,big)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=arm
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),compress=True)
