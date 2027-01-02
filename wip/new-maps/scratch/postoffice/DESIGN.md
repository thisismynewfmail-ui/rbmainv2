# The Dead Letter Office -- design sheet
Hook: a palace of the post, at night in the snow, whose front is itself a giant airmail letter; inside, a double-helix
tower of belts and stairs, giant pigeonholes, a flock of letters that wants to be delivered, and a sea of letters below.

Levels: V -13 sea bed | B -7 basement | G 0 snow | M 5 main | U 17 upper | A 29 attic/roof | vault 44-52
Footprint X -64..64, Z -50..64 (south = street front). T 1.2 outer, P 0.8 partitions.
HALL x -36..36, z -48.8..33.6; helix square Q x -17..17, z -25..9 (centre 0,-8), lane 7.5, belts 3.5, lift 12x12
 H1: SW(B) NW(-1) NE(M) SE(11) SW(U) NW(23) NE(A);  H2: NE(B) SE(-1) SW(M) NW(11) NE(U) SE(23) SW(A)
 galleries: W 12 deep (x -36..-24, cubbies -36..-31), E 8 (28..36), N (z -48.8..-40.8), S (25.6..33.6)
 bridges U: SW->W gallery (x -24..-17, z 1.5..9), NE->E (x 17..28, z -25..-17.5); A: SW->S (z 9..25.6), NE->N
M: telegraph(NW) canteen(W) W stair | counter hall (S) | press(NE, double height) customs(E) inspectors=pen(SE)
U: reading room, uniforms, stair, forms, PMG office, dormitory, stamp museum, press balcony, canopy roof (N)
A: returned goods + umbrellas (W), clock room (S), roof terrace (E, SE, SW) with pigeon loft
B: belts, boiler room, W stair, suspicious parcels, mail rail platform (N), quay + sea of letters (S)
Outside: docks (y5) + 3 vans + yard (N), W park, E lane, street + giant pillar box (drop into sea) + bakery (S)
One-way drops: pillar box -> sea; PMG glass tube U->sea; balconies.
