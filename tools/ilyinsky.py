"""North end of Ilyinsky Lane. Metres east and north of the survey origin.

Keep the original OSM way as a stable identifier. The old four-corner
dwelling at 25 has been replaced by the stepped parcel centre. The new
outline is estimated from the end of the tower, the lane, photographic
proportions and the area of the visible roof. See ilyinsky_references.md.
"""
from math import cos, sin, radians, hypot
from random import Random
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

NUMBER = 95867627
WIDTH, DEPTH, RETURN, WING = 28.18, 17.48, 4.18, 5.94
ANGLE = radians(208)


def pickup(x, y):
    """Left to right facing the display windows, then into the building."""
    # Anchor the western end at the footpath. In the previous local
    # coordinates the eastern wall moves 0.72 m towards this fixed end.
    x += .72
    return (round(262.70 + cos(ANGLE) * x - sin(ANGLE) * y, 3),
            round(421.47 + sin(ANGLE) * x + cos(ANGLE) * y, 3))


def replace_house(ways):
    corners = [(0, 0), (WIDTH, 0), (WIDTH, WING), (WIDTH - RETURN, WING),
               (WIDTH - RETURN, DEPTH), (0, DEPTH)]
    outline = Polygon([pickup(x, y) for x, y in corners])
    assert outline.exterior.is_ccw and 441 < outline.area < 448
    ways[NUMBER] = outline, {**ways[NUMBER][1], 'building': 'commercial',
                             'name': 'Пункты выдачи · Ильинский, 25'}


# The 2026 photo from Leskova shows paving directly in front of the shop
# with a low step down to a wider block-paved forecourt. It is possible to
# drive up from the gravel turnaround. The two ends face informal access.
def frontage(x0, x1, y0, y1):
    return Polygon([pickup(x, y) for x, y in
                    [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]])


def parking(car):
    # The actual cars vary. Keep a gap to the stair and the marked routes.
    # The same fleet and clearance routine is used on the whole street.
    for x,y,t in [(198.7, 354.1, 121), (201.3, 355.65, 123),
                  (215.9, 361.1, 124), (222.0, 364.6, 122),
                  (221.4, 423.3, 26), (224.5, 427.2, 41),
                  (229.7, 421.1, 118), (232.45, 422.64, 119)]:
        car(x,y,radians(t))


def locale(ways, buildings, stalls, road, side, dirt, props, trees, prop, fence, solid, walks, wires):
    """Dress the lane after the existing car and landing clearance passes.

    Isolate the additions from the random stream that places trees in the
    rest of the city. The gates on public paths remain open. All the fixed
    spans enter the same line collision set used by the navigation grid.
    """
    def path(coords, width):
        return LineString(coords).buffer(width*.5, quad_segs=3, cap_style=2)
    def foot(coords, width=1.65):
        walks.append([width, coords, ''])
        return path(coords, width)
    def mapped(key):
        return ways[key][0]
    drive = Polygon([(188.5,346.5), (198.2,356.98), (211.7,362.2), (225.4,371.08),
                     (231.1,362.2), (211.5,351.35), (205,350), (195.4,341.7)])
    drive = drive.difference(buildings)
    go = path([(241.9, 367.41), (235.27, 381.27), (238.54, 386.7),
               (241.98, 391.25), (236.34, 401.85), (234.7, 406.3)], 1.45)
    shop = mapped(NUMBER)
    stoop = frontage(-1.12, WIDTH+1.3, -1.44, .2)
    apron = frontage(-1.13, WIDTH+1.3, -8.62, -1.39)
    gravel = Polygon([(213,417.8),(216.8,414.1),(233.2,405.4),
                      pickup(WIDTH+1.24,-1.35),pickup(-1.12,-1.35),(267.5,428.7),
                      (257.9,438.65),(237,443.8),(218.6,445.6),(203.95,437.4)])
    # Close the tiny triangular turf gaps at both ends of the junction.
    gravel=gravel.union(frontage(WIDTH+1.02,WIDTH+3.26,-1.55,-.42))
    # Tie the northern end of the passage to the raised threshold instead
    # of leaving a floating band of paving where the old cottage stood.
    raised = unary_union([stoop, frontage(WIDTH+.88, WIDTH+1.67, 1.44, 3.05),
                          shop.buffer(1.13,join_style=2),
                          foot([(268.1,372.6),(269.11,370.79),(271.01,368.96),(274.57,365.75),(277.21,362.04)],1.76),
                          foot([(239.6,402.19),(235.64,405.23),pickup(WIDTH-.90,-1.06)]),
                          foot([(190.35,354.36),(181.4,365.3),(172.1,386.7),(179.8,393.52)],1.38),
                          foot([(240.4,364.63),(241.66,373.04),(239.5,380.75),
                                (239.55,386.12),(236.1,392.99),(231.9,399.5),
                                (233.45,405.3),(237.6,408.44)],1.53)])
    # Cut back the diagonal path to the straight kerb. Otherwise its
    # tip protrudes into the block paving by the service door.
    above = raised.difference(buildings).difference(
        frontage(-1.13, WIDTH+1.3, -8.62, -1.44))
    large = gravel.union(apron)
    side = side.difference(large.union(drive)).union(above).difference(buildings).buffer(0)
    road = road.union(drive).union(apron).difference(side.union(buildings)).buffer(0)
    dirt = dirt.union(go).union(gravel).difference(unary_union([side,road,buildings])).buffer(0)

    # Frontage opposite the derelict No. 23 and the end of the lane.
    # Leave the paved approach clear in the later image with three signs.
    walls = []
    def rail(points, key='Yard railing', gaps=None):
        line = LineString(points)
        if gaps is not None:
            line = line.difference(gaps)
        if line.is_empty:return
        walls.append(line)
        fence(line,key)
    doors = unary_union([side.buffer(.36),road.buffer(.45),stalls.buffer(.55),
                         buildings.buffer(.23)])
    # Leskova 21. Mapped southern edge and the black railing on the bend.
    rail(list(mapped(332249156).coords),gaps=doors)
    rail([(238.554,386.733),(237.28,389.8),(230.1,403.56),
          (214.88,425.63),(203.22,437.09),(182.16,424.26),
          (165.43,409.56),(169.91,400.36)],gaps=doors)
    rail([(169.91,400.36),(171.97,391.59),(189.85,360.53),(191.727,355.783)],gaps=doors)
    # Outer edge of the open parking court at No. 21. Keep the gate open.
    rail(list(mapped(938690536).coords), gaps=Point(293.7,371.74).buffer(3.01))
    rail([(300.086,359.748),(282.6,351.52),(278.95,350.02)])
    rail([(289.096,380.329),(272.49,371.44),(267.4,370.55)],'Lane sheet',doors)
    # Agricultural plots beyond the road and return to the tower's garden.
    rail([(269.14,437.43),(273.61,423.27),(282.89,402.81),(289.1,391.23),
          (299.2,372.81),(308.99,353.28),(312.19,348.73)],'Lane sheet',
         Point(299.29,372.78).buffer(3.04))
    rail([(272.7,405.45),(264.52,401.43),(248.26,392),(243.88,391.37)],'Lane sheet')
    # The July shop photograph looks down the side path to the yellow
    # supply. The solid temporary fence across that view has been cleared.
    # Retain the sheet fence behind the site and across the lane.

    # Paired distribution lines on concrete supports. The original row of
    # generic light fittings on the lane misses the wire and the road edge.
    posts=[(267.6,430.3),(273.8,403.65),(290.1,374.3),(303.75,346.76),(321.8,323.62)]
    props['Lamp'][:]=[p for p in props['Lamp'] if not (
        (p[0]-278.035)**2+(p[1]-398.672)**2<.1 or
        (p[0]-254.492)**2+(p[1]-435.011)**2<.1)]
    for px,py in posts:
        prop('Line post',px,py,radians(-63))
        solid(Point(px,py).buffer(.137,quad_segs=2),7.49)
    for h in (6.45,7.14):
        for a,b in zip(posts,posts[1:]):wires.append([a,b,h])
    # Tall birches and shrubs in the old plot, and the forked tree visible
    # above the fence beside the main wire. Do not plant through new paths.
    combined = unary_union([road,side,dirt,buildings.buffer(.9),*walls])
    keep = combined.buffer(.52)
    trees[:] = [t for t in trees if not (154<t[0]<326 and 322<t[1]<464 and
                 keep.contains(Point(t[0],t[1])))]
    rng = Random(95867627)
    before=len(trees)
    def plant(x,y,height,kind):
        if keep.contains(Point(x,y)):return
        if any(abs(x-a)<5 and abs(y-b)<5 and hypot(x-a,y-b)<max(1.4,min(4.3,(height+c)*.17))
               for a,b,c,*_ in trees):return
        trees.append([round(x,2),round(y,2),round(height,2),kind,round(rng.random()*6.28,2)])
    for x,y,h in [(266.76,426.72,13.8),(269.4,429.96,12.7),(242.33,398.51,8.36),
                  (266.6,400.4,11.58),(246.04,393.41,8.96),(235.02,392.64,7.78)]:
        plant(x,y,h,0)
    for x,y,n,r in [(257.44,387.9,71,15),(254.6,357.65,28,11),(245.89,378.51,23,8.2),
                    (230.43,392.19,18,6.6),(259,442.63,24,15.1),(228,451.3,22,10),
                    (307.99,401.52,41,15),(196.77,422.18,16,11.5),(209.2,389,19,12)]:
        for i in range(n):
            a=rng.random()*6.283
            l=r*rng.random()**.5
            low=i%4!=0
            plant(x+cos(a)*l,y+sin(a)*l,rng.uniform(1.,2.65) if low else rng.uniform(6,13.3),
                  4 if low else rng.choice([1,0,1,3]))
    # One low shrub flanks the west path.
    plant(*pickup(34.50,.41),1.62,4)
    print('Ilyinsky Lane:',round(shop.area,1),'m²,',len(trees)-before,
          'additional plants,',round(sum(w.length for w in walls),1),'m of yard rail and sheeting')
    return road,side,dirt
