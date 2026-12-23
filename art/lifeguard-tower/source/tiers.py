"""Which part shows at which tier. One table for the game, the pictures and the checks. a = Beach patrol, b = Rescue."""
BODY='LP_UpArm_R LP_Flipper_R LP_UpArm_L LP_Flipper_L LP_Ring LP_Body'.split()
PARTS=[(n,lambda a,b:True) for n in 'LP_Base LP_Torso LP_Head LP_Tusks LP_Pad_L LP_Pad_R LP_Eye_L LP_Eye_R LP_Lid_L LP_Lid_R LP_Brow_L LP_Brow_R'.split()]+[(n,lambda a,b:a<3) for n in BODY]+[('LP_Foot_L',lambda a,b:a<3),('LP_Foot_R',lambda a,b:a<3),('LP_Whistle',lambda a,b:a<6)]+[
('LP_Legs',lambda a,b:a<6),('LP_Platform',lambda a,b:a<6),('LP_Roof',lambda a,b:b<6),('LP_Slide',lambda a,b:a<4),('LP_Cap',lambda a,b:a<2),
('P1_Slide',lambda a,b:1<=a<6),('P1_Rack',lambda a,b:1<=a<6),('P2_SwimCap',lambda a,b:a>=2),
('P3_Body',lambda a,b:a>=3),('P3_Foot_L',lambda a,b:3<=a<6),('P3_Foot_R',lambda a,b:3<=a<6),('P3_UpArm_L',lambda a,b:3<=a<6),('P3_Flipper_L',lambda a,b:3<=a<6),('P3_UpArm_R',lambda a,b:3<=a<6),('P3_Flipper_R',lambda a,b:3<=a<6),('P3_Barbell',lambda a,b:3<=a<6),('P3_Gym',lambda a,b:3<=a<6),
('P4_Board',lambda a,b:4<=a<6),('P4_Stand',lambda a,b:4<=a<6),
('P5_Flag_1',lambda a,b:5<=a<6),('P5_Flag_2',lambda a,b:5<=a<6),('P5_Flag_3',lambda a,b:5<=a<6),('P5_Flag_4',lambda a,b:5<=a<6),('P5_Barrier_L',lambda a,b:5<=a<6),('P5_Barrier_R',lambda a,b:5<=a<6),('P5_Sign',lambda a,b:5<=a<6),
('P6_Leg_L',lambda a,b:a>=6),('P6_Leg_R',lambda a,b:a>=6),('P6_UpArm_L',lambda a,b:a>=6),('P6_Flipper_L',lambda a,b:a>=6),('P6_UpArm_R',lambda a,b:a>=6),('P6_Flipper_R',lambda a,b:a>=6),('P6_Whistle',lambda a,b:a>=6),('P6_Cape',lambda a,b:a>=6),('P6_Backpack',lambda a,b:a>=6),
('R1_Kit',lambda a,b:b>=1),('R2_TaxiSign',lambda a,b:2<=b<6),('R2_BusStop',lambda a,b:b>=2),('R3_Station',lambda a,b:b>=3),('R3_ArmBase',lambda a,b:b>=3),('R3_Arm1',lambda a,b:b>=3),('R3_Arm2',lambda a,b:b>=3),('R3_Rings',lambda a,b:b>=3),
('R4_Jacket',lambda a,b:b>=4),('R4_Jackets',lambda a,b:b>=4),('R5_Heli',lambda a,b:b==5),('R5_Rotor',lambda a,b:b==5),('R5_TailRotor',lambda a,b:b==5),
('R6_Pad',lambda a,b:b>=6),('R6_Heli',lambda a,b:b>=6),('R6_Rotor',lambda a,b:b>=6),('R6_TailRotor',lambda a,b:b>=6),('R6_Halo',lambda a,b:b>=6),('R6_Wing_L',lambda a,b:b>=6),('R6_Wing_R',lambda a,b:b>=6),('R6_TaxiSign',lambda a,b:b>=6)]
def legal(a,b):return min(a,b)<=2 and 0<=min(a,b) and max(a,b)<=6
def visible(a,b):return [n for n,f in PARTS if f(a,b)]
