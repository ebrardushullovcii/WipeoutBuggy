"""Which part shows at which tier. One table for the game, the pictures and the checks. a = Stunt show, b = Kickboxer."""
CARDS=['KK_Card']+['KK_Card_%02d'%k for k in range(11)]
PARTS=[('KK_Base',lambda a,b:True),('KK_Ramp',lambda a,b:a<1),('KK_Leg_L',lambda a,b:b<3),('KK_Leg_R',lambda a,b:b<4)]+[(n,lambda a,b:True) for n in 'KK_Hips KK_Tail KK_Torso KK_Head KK_Jaw KK_Eye_L KK_Lid_L KK_Brow_L KK_Eye_R KK_Lid_R KK_Brow_R KK_Ear_L KK_Ear_R KK_Kid KK_Kid_Head KK_Kid_Pull'.split()]+[
('KK_Headband',lambda a,b:a<3),('KK_UpArm_L',lambda a,b:a<3),('KK_Forearm_L',lambda a,b:a<3),('KK_UpArm_R',lambda a,b:a<3),('KK_Forearm_R',lambda a,b:a<3),('KK_Megaphone',lambda a,b:a<3),
('KK_Kid_Sling',lambda a,b:b<2),('KK_Kid_Band_L',lambda a,b:b<2),('KK_Kid_Band_R',lambda a,b:b<2),('KK_Coconut',lambda a,b:b<2),
('S1_Ramp',lambda a,b:a>=1),('S1_Arrow_1',lambda a,b:a>=1),('S1_Arrow_2',lambda a,b:a>=1),('S1_Arrow_3',lambda a,b:a>=1),('S1_Arrow_4',lambda a,b:a>=1),
('S2_Judge_L',lambda a,b:a>=2),('S2_Judge_R',lambda a,b:a>=2),
('S3_Hoop',lambda a,b:a>=3),('S3_FX_Flames',lambda a,b:a>=3),('S3_UpArm_L',lambda a,b:a>=3),('S3_Forearm_L',lambda a,b:a>=3),('S3_UpArm_R',lambda a,b:a>=3),('S3_Forearm_R',lambda a,b:a>=3),('S3_Helmet',lambda a,b:a>=3),('S3_Cape',lambda a,b:a>=3),
('S4_Stand',lambda a,b:a>=4),('S5_Buggy_L',lambda a,b:a>=5),('S5_Buggy_R',lambda a,b:a>=5),('S5_Buggy_Tail',lambda a,b:a>=5),
('S6_Hoops',lambda a,b:a>=6),('S6_FX_Flames',lambda a,b:a>=6),('S6_Ten',lambda a,b:a>=6),('S6_EarRocket_L',lambda a,b:a>=6),('S6_EarRocket_R',lambda a,b:a>=6),('S6_FX_Fireworks_L',lambda a,b:a>=6),('S6_FX_Fireworks_R',lambda a,b:a>=6),
('K1_Telescope',lambda a,b:b>=1),('K2_Fork',lambda a,b:b>=2),('K2_Band_L',lambda a,b:b>=2),('K2_Band_R',lambda a,b:b>=2),('K2_Coconut',lambda a,b:b>=2),('K2_Net',lambda a,b:b>=2),
('K3_Thigh_L',lambda a,b:b>=3),('K3_Spring_L',lambda a,b:b>=3),('K3_Shoe_L',lambda a,b:3<=b<6),('K3_Pins',lambda a,b:b>=3),
('K4_Thigh_R',lambda a,b:b>=4),('K4_Spring_R',lambda a,b:b>=4),('K4_Shoe_R',lambda a,b:b>=4),
('K5_Toecap_L',lambda a,b:b==5),('K5_Toecap_R',lambda a,b:b>=5),('K5_Belt',lambda a,b:b>=5),
('K6_Boot',lambda a,b:b>=6),('K6_Wing_L',lambda a,b:b>=6),('K6_Wing_R',lambda a,b:b>=6),('K6_FX_Flame',lambda a,b:b>=6),('K6_KidBoot',lambda a,b:b>=6)]
def legal(a,b):return min(a,b)<=2 and 0<=min(a,b) and max(a,b)<=6
def visible(a,b):return [n for n,f in PARTS if f(a,b)]
