"""Courtyard routes between modelled entrance treads and the lanes.

The first four fields of each record are the centre and outward unit vector
of the last step in district metres. ArchitectureTest.Entries independently
measures them from the imported Blender meshes. Lengths and widths are
reconstructed from courtyard and overhead views. A length of zero means
the original paved surface already meets that step.
"""
from math import hypot, sqrt, cos, sin, atan2, pi
from shapely.geometry import LineString, Polygon, Point
from shapely.affinity import translate
from shapely.ops import unary_union
from shapely import contains_xy, prepare

STANDARD, BROAD, LOW = 2.24, 2.87, -2.28
ENTRIES = {
    # Ilyinskaya 30
    94511642: [
        (335.34, -58.71, -0.532, 0.847, 4.65, BROAD),
        (315.78, -70.99, -0.532, 0.847, 4.31, BROAD),
    ],
    # Frunze 47
    94511643: [
        (45.66, 266.68, 0.847, 0.532, 5.2, BROAD),
    ],
    # Frunze 51
    94511646: [
        (240.43, -35.41, 0.859, 0.512, 5.4, BROAD),
        (228.92, -19.98, 0.859, 0.513, 5.4, STANDARD),
        (223.09, 10.09, 0.837, 0.548, 5.5, STANDARD),
        (213.01, 25.17, 0.837, 0.548, 4.5, STANDARD),
        (202.75, 43.88, 0.836, 0.548, 5.7, STANDARD),
        (186.21, 66.00, 0.836, 0.548, 4.9, STANDARD),
    ],
    # Leskova 23, east
    95867575: [
        (97.21, 319.43, 0.542, -0.841, 10.9, STANDARD),
        (117.55, 332.74, 0.542, -0.840, 11.1, STANDARD),
        (137.91, 345.84, 0.543, -0.840, 10.9, STANDARD),
        (157.41, 358.26, 0.542, -0.840, 10.9, STANDARD),
    ],
    # Lebedevskaya 26
    95867595: [
        (182.34, 233.09, 0.542, -0.840, 3.4, STANDARD),
        (150.17, 256.60, -0.542, 0.840, 6.5, STANDARD),
        (149.05, 226.08, -0.542, 0.841, 4.3, STANDARD),
        (158.64, 217.70, 0.542, -0.840, 3.85, STANDARD),
        (186.24, 205.04, 0.542, -0.840, 2.8, LOW),
    ],
    # Leskova 23, west
    95867597: [
        (48.91, 303.23, 0.535, -0.845, 7.45, STANDARD),
        (69.39, 316.03, 0.536, -0.844, 12.75, STANDARD),
    ],
    # Frunze 51 k2
    95867646: [
        (314.72, 6.11, -0.532, 0.847, 4.1, STANDARD),
        (294.69, -6.45, -0.532, 0.847, 4.2, STANDARD),
    ],
    # Frunze 49 k2
    95867655: [
        (234.46, 177.67, 0.858, 0.514, 7, STANDARD),
        (215.50, 175.09, -0.858, -0.514, 3.8, LOW),
        (227.84, 154.50, -0.858, -0.514, 3.8, STANDARD),
        (206.52, 129.38, -0.513, 0.858, 5.65, STANDARD),
        (225.22, 140.55, -0.513, 0.858, 6.1, STANDARD),
    ],
    # Frunze 53
    95867660: [
        (272.37, -122.02, -0.860, -0.511, 6.95, BROAD),
        (304.28, -125.77, 0.246, 0.969, 5.8, STANDARD),
    ],
    # Frunze 51 k3
    95867668: [
        (342.37, 48.94, -0.844, -0.536, 6.6, STANDARD),
        (356.17, 27.21, -0.844, -0.536, 3.9, STANDARD),
        (370.04, 5.38, -0.844, -0.536, 5.8, STANDARD),
        (374.28, -19.10, -0.844, -0.536, 0, STANDARD),
    ],
    # Frunze 49
    95867670: [
        (92.09, 187.71, 0.848, 0.530, 4.9, STANDARD),
        (79.44, 207.84, 0.848, 0.531, 4.4, STANDARD),
        (156.41, 116.22, 0.831, 0.556, 5.8, STANDARD),
        (143.73, 136.53, 0.831, 0.556, 5.4, STANDARD),
        (130.18, 156.22, 0.831, 0.556, 4.9, STANDARD),
        (116.73, 175.59, 0.831, 0.556, 4.85, STANDARD),
    ],
    # Lebedevskaya 24
    95867673: [
        (269.54, 307.74, -0.538, 0.843, 3.7, STANDARD),
        (253.95, 297.78, -0.538, 0.843, 4.4, STANDARD),
        (243.69, 299.60, 0.842, 0.540, 4.3, STANDARD),
        (234.36, 314.15, 0.842, 0.540, 3.75, STANDARD),
        (225.03, 328.70, 0.842, 0.540, 0, STANDARD),
        (215.70, 343.25, 0.842, 0.540, 0, STANDARD),
    ],
    # Ilyinskaya 19
    103101946: [
        (394.43, 65.51, 0.001, -1.000, 5.15, STANDARD),
        (411.01, 47.84, -1.000, -0.002, 7.25, STANDARD),
    ],
    # Ilyinsky 21
    109972592: [
        (276.58, 361.70, 0.882, 0.472, 3.2, STANDARD),
    ],
    # Leskova 21
    169317900: [
        (210.58, 368.26, 0.572, -0.820, 7.2, STANDARD),
        (197.51, 410.41, -0.819, -0.574, 4.13, STANDARD),
    ],
}

# Each item is a width in metres followed by centreline stations. Small
# asphalt courts augment the survey's narrow road centreline buffers.
COURTS = [
    # Service doors on the south of Frunze 56I and in the courtyard
    # behind Leskova 23. Keep manoeuvring room in front of the shutters.
    (7.25, [(-37.34,-20.58),(-20.11,-8.22),(-14.63,-9.24)]),
    (5.15, [(-36.13,-20.57),(-31.59,-26.82)]),
    (6.35, [(104.12,297.22),(119.22,306.63),(123.75,311.46),(134.36,317.76)]),
    (4.62, [(124.16,320.68),(135.29,303.51)]),
    (4.42, [(100.23,295.79),(92.34,305.57)]),
    # Frunze 47, including the turning space linking the two drives.
    (7.4, [(41,282),(49,278),(56,268),(61,260)]),
    (6.2, [(42,283),(32,287),(23,289)]),
    # Frunze 49. The northern pair steps back from the other four sections.
    (7.7, [(82,219),(91,204),(104,183),(112,183),(120,182)]),
    (6.3, [(81,218),(74,227)]),
    (10.6, [(115,189),(124,181),(145,152),(169,116),(168,108)]),
    # Frunze 51. Keep the two narrow forecourts by the stagger in the block.
    (9.2, [(248,-43),(244,-31),(234,-16),(239,-9),(237,5),
           (222,29),(205,54),(192,75)]),
    (7.8, [(242,-32),(252,-28)]),
    (8.4, [(231,-15),(247,-11)]),
    (8.0, [(231,11),(235,16)]),
    (6.3, [(217,31),(222,35)]),
    # West end of Leskova 23 and the long parking bays to its east.
    (8.0, [(40,286),(52,296),(67,305),(81,306),(91,304)]),
    (7.9, [(89,301),(115,317),(141,334),(164,349)]),
    (7.1, [(195,355),(211,360),(225,365)]),
    # Leskova 21, the ramp around the inside corner.
    (5.4, [(163,397),(173,395),(179,398),(195,409),(201,412)]),
    # The elbow at Lebedevskaya 24.
    (6.4, [(234,319),(247,302),(256,308),(267,314)]),
    (5.6, [(207,340),(220,350),(230,338)]),
    # Service courts behind Ilyinskaya and Frunze 53.
    (6.05, [(304,-74),(316,-67),(334,-54)]),
    (6.4, [(285,-9),(316,11),(331,19)]),
    (6.4, [(282,-112),(298,-116),(313,-120),(321,-129)]),
    (6.1, [(342,42),(347,30),(352,22),(370,3)]),
]
PAVING = [
    # Existing service gates and the open triangular space at the corner.
    (2.5, [(86,287),(79.54,284.32),(84.86,273.85),(90.33,277)]),
    (2.25, [(83.29,278.08),(79.84,275.36),(76.95,280.9)]),
    (2.11, [(230,364),(238.71,362.63),(242.79,368.23),(238.16,376.01)]),
    (1.89, [(395.45,-184.45),(393.81,-182.04),(382.14,-177.51)]),
    # Front walks run parallel to the buildings, set back from the kerbs.
    (1.64, [(45,277),(52,267),(60,254)]),
    (1.98, [(75,222),(86,204),(98,185),(108,181),(114,181)]),
    (1.93, [(116,181),(143,142),(161,114),(165,108)]),
    (1.92, [(246,-41),(239,-28),(230,-15),(236,-8),(228,9),
            (215,28),(193,61),(185,73)]),
    (1.92, [(48,298),(73,314),(80,309),(93,313),(162,359)]),
    # No. 99. Stay inside the fence. The kindergarten's paths loop
    # around the classroom wings and keep the playground clear.
    (2.18, [(150.22,256.61),(153.37,258.63),(149.84,264.01)]),
    (1.64, [(114,250),(135,218),(154,189),(166,182),(203,207),(212,214),
            (185,254),(174,271),(139,249),(135,244)]),
    (2.03, [(143,241),(137,236),(166,194)]),
    (1.83, [(147,229),(144,227),(137,222),(131,229)]),
    (1.93, [(160,215),(153,210),(147,207),(143,208)]),
    (1.93, [(183,231),(188,224),(200,232)]),
    (2.12, [(188,203),(198,210),(205,209)]),
    (1.8, [(157,186),(162,178),(175,185),(187,193),(189,198),(188,203)]),
    # Link the recessed doors at Leskova 21 and Ilyinsky 21.
    (2.28, [(195,408),(190,404),(186,410),(173,426)]),
    (1.89, [(253,350),(247,360),(246,368),(235,371),(224,365)]),
    (2.05, [(246,370),(266,378),(277,361)]),
    (2.42, [(214.6,342.64),(217.3,344.36)]),
    # West shop entrances. Separate aprons at WB and the next office.
    (2.4, [(272,-132),(275,-131),(284,-145),(314,-152),(323,-145)]),
    (2.65, [(284,-143),(282,-146),(277,-144),(261,-120)]),
    (1.87, [(307,-122),(318,-125)]),
    # Owner service at Frunze 49 k2.
    (2.06, [(205,108),(212,112),(216,115),(239,128)]),
]

def ribbons(groups):
    for w,p in groups:
        yield LineString(p).buffer(w*.5,quad_segs=3,join_style=2,mitre_limit=2)

# The west path at Ilyinsky Lane 21 ends at a blank wall. Keep its paving
# and plant clearance independently of the single front entrance.
SIDE_PATHS = {109972592: [(257.73, 351.62, -0.881, -0.472, 4.05, STANDARD)]}

def tread_paths():
    for osm,items in ENTRIES.items():
        for x,y,u,v,length,width in items+SIDE_PATHS.get(osm,[]):
            if length:
                yield osm,width,[(x-u*.6,y-v*.6),(x+u*length,y+v*length)]

def leskova_edge(props):
    # Stations measured from the bend in Leskova, positive to the west.
    # The 2025 frames show an inset asphalt bay between the kerb and walk.
    angle=atan2(224.11-29.725,454.026-143.609)
    def station(along,away):
        return [round(-143.609-along*cos(angle)+away*sin(angle),3),
                round(224.11-along*sin(angle)-away*cos(angle),3)]
    bay=Polygon([station(u,v) for u,v in ((13,3.77),(16,6.24),(94,6.24),(99,3.77))])
    verge=Polygon([station(u,v) for u,v in ((9,5.4),(103,5.4),(103,8.94),(9,9.54))])
    for k,at in enumerate([14.6,62.7]):
        location=station(at,6.66)
        props['Parking'].append([*location,round(angle-pi*.5,5),1.,'ffffff'])
        if k==1:
            props['Permit panel'].append([*location,round(angle-pi*.5,5),1.,'ffffff'])
    for pole in props['Lamp']:
        x,y=pole[:2]
        if -228<x<-146 and 170<y<202:
            along=(-143.609-x)*cos(angle)+(224.11-y)*sin(angle)
            pole[:2]=station(along,8.89)
    return bay,verge


def access(road,side,dirt,buildings,play,trees,unsafe,roadmap,props):
    def strip(w,points):
        return LineString(points).buffer(abs(w)*.5,cap_style=2)
    bay,verge=leskova_edge(props)
    apron=list(ribbons(COURTS))
    pads=[verge,*ribbons(PAVING)]
    for way,w,p in tread_paths():
        (apron if w<0 else pads).append(strip(w,p))
        roadmap.append([abs(w),p,''])
    # Low thresholds at two of the entrances meet the asphalt directly.
    # The raised pavement would have covered the bottom step.
    for width,points in COURTS+PAVING:
        roadmap.append([width,points,''])
    hard=unary_union(apron).difference(buildings).difference(play)
    paving=unary_union(pads).difference(buildings).difference(play)
    # Maintain the existing carriageways and keep the landing pads above
    # added hardstanding. Each pavement edge uses the usual stone kerb.
    road=road.union(hard.difference(paving)).union(bay).buffer(0)
    side=side.union(paving).difference(road).buffer(0)
    # The unfinished Leskova site has a cleared work yard, an overgrown
    # open court and two rutted approaches. Preserve the shared pads.
    site=Polygon([(-202,145),(-183,169),(-175,183),(-139,208),
                  (-108,191),(-88,150),(-104,125),(-183,76),(-199,94),
                  (-172,115),(-150,131),(-164,144),(-183,132)])
    court=Polygon([(-185,126),(-153,154),(-133,163),(-123,145),(-157,125)])
    ruts=list(ribbons([(3.55,[(-199,91),(-207,120),(-202,145),(-206,164),(-194,187)]),
                       (3.45,[(-103,134),(-79,125),(-59,129)])]))
    ruts.append(LineString([(-206.6,160.53),(-193.41,173.80),(-186.62,178.11),
                            (-180.76,175.01),(-162,186.81)]).buffer(3.21,quad_segs=4))
    works=site.difference(court).union(unary_union(ruts)).difference(buildings)
    dirt=dirt.union(works).difference(side.union(road)).buffer(0)
    # Only move procedural trees whose trunks would now pierce new paving.
    # Prefer their original grass island or the nearest reachable verge.
    covered=unary_union([hard,paving,works,bay]).buffer(.42)
    excluded=unary_union([unsafe,covered,side,road,dirt,play,buildings])
    prepare(covered)
    prepare(excluded)
    moved=0
    crowded=[]
    for t in trees:
        if not contains_xy(covered,t[0],t[1]):continue
        for i in range(1,1901):
            r=sqrt(i)*.475
            x=round(t[0]+r*cos(i*2.39996),2)
            y=round(t[1]+r*sin(i*2.39996),2)
            if contains_xy(excluded,x,y):continue
            if any(other is not t and abs(x-other[0])<4.6 and abs(y-other[1])<4.6 and
                   hypot(x-other[0],y-other[1])<max(1.7,min(4.5,(other[2]+t[2])*.16))
                   for other in trees):continue
            t[0],t[1]=x,y
            moved+=1
            break
        else:crowded.append(t)
    for t in crowded:trees.remove(t)
    print('Frontages:',moved,'plants moved onto nearby verges and',len(crowded),'removed')
    return road,side,dirt


# Existing procedural parallel parking positions landing in a doorway.
# Reuse the same curb and model. Coordinates are local to this survey.
PARKING = {
    (212.124,173.338): (213.479,169.345),
    (225.407,330.691): (224.183,332.567),
    (224.735,152.45): (221.678,155.455),
    (354.182,23.055): (355.111,21.753),
    (315.056,-68.582): (310.821,-70.199),
    (371.553,-23.405): (372.428,-24.744),
    (147.058,260.63): (146.663,261.196),
    (201.867,131.157): (201.317,130.829),
    (215.483,346.066): (214.807,347.153),
    # 23A. The spring pickup photos show a parallel car left of the
    # planter guard, leaving the two concrete stops and door approach clear.
    (131.070,323.011): (136.457,323.256),
    # 51 к4. Pull the liftback forward along its bay. The approach to
    # the dispenser is then open on the same side as in the photographs.
    (60.324,-2.382): (58.623,-3.435),
}

def clear_landings(props,carboxes,solids):
    """Shift the model, contact field and barrier together after placement."""
    for name in ('Wagon','Saloon','Crossover','Courier','Compact','City','SUV','Estate','Liftback'):
        for car in props[name]:
            src=tuple(car[:2])
            if src not in PARKING:continue
            x,y=PARKING[src]
            p=Point(src)
            j=next(i for i,(a,b,_) in enumerate(carboxes) if hypot(a-src[0],b-src[1])<.001)
            k=next(i for i,g in enumerate(solids) if len(g)==4 and
                   abs(sum(v[0] for v in g)*.25-src[0])<.002 and
                   Polygon(g).centroid.distance(p)<.002)
            a,b,G=carboxes[j]
            moved=translate(G,x-a,y-b)
            carboxes[j]=(x,y,moved)
            solids[k]=[[round(u,3),round(v,3)] for u,v in list(moved.exterior.coords)[:-1]]
            car[0],car[1]=x,y
    return unary_union([p for x,y,p in carboxes])

