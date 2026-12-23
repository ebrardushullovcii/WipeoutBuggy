# Where the last four parts sit on the buggy, in the same format as more-weapons/source/place_list.py: (position, turn about Z, name). First place first.
ROOF=((0,.30,2.18),180,'Roof, middle');HOOD=((0,-1.02,1.045),180,'Hood, middle');WING=((0,1.64,1.505),180,'Rear wing, middle');SEAT=((.33,.04,.91),180,'Passenger seat')
RIGHT=((-1.62,.0,.42),-90,'Right running board');LEFT=((1.62,.0,.42),90,'Left running board')
FEN_L=((1.16,1.46,1.34),180,'Left rear fender');FEN_R=((-1.16,1.46,1.34),180,'Right rear fender')
MINE={
 'Coffin':dict(weapon='Sunscreen slick',file='sunscreen',step=6,levels=(3,4,5),spots=[ROOF,((0,2.62,.50),180,'Rear bumper'),((0,-2.55,.60),180,'Front bumper'),((0,-1.12,1.06),180,'Hood, middle'),((0,2.12,1.53),180,'Rear wing, edge'),((1.18,1.80,1.36),180,'Left rear fender'),((-1.18,1.80,1.36),180,'Right rear fender')]),
 'Cat':dict(weapon='Lightning link',file='lightning',step=4,spots=[ROOF,HOOD,WING,((0,2.46,.50),180,'Rear bumper'),((0,-2.40,.60),180,'Front bumper'),RIGHT,LEFT,FEN_L,FEN_R,((0,1.98,1.53),180,'Rear wing, edge')]),
 'IroningBoard':dict(weapon='Ghost cars',file='ghosts',step=4,spots=[ROOF,HOOD,WING,((0,2.46,.50),180,'Rear bumper'),((0,-2.40,.60),180,'Front bumper'),SEAT,RIGHT,LEFT]),
 'BabySeat':dict(weapon='Roof tower',file='babies',step=4,twins=.235,spots=[WING,ROOF,HOOD,((0,2.42,.50),180,'Rear bumper'),((0,-2.36,.60),180,'Front bumper'),RIGHT,LEFT,FEN_L,FEN_R,((0,1.98,1.53),180,'Rear wing, edge')]),
}
