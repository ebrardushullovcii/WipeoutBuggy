exec(open('source/stage.py').read())
for N in os.getenv('HEROES','surfer tower-breaker').split():
 B=N=='tower-breaker'
 
 stage()
 add(N)
 bpy.data.objects['Shoreline • turntable'].rotation_euler.z=.36 if B else -.34
 bpy.context.scene.frame_set(int(os.getenv('FRAME','10' if B else '8')))
 if B:shoot(N,(3.12,-7.05,2.31),(0,-.25,1.393),48,4)
 else:shoot(N,(-2.39,-4.8,1.68),(.088,-.136,1.004),49,3)
