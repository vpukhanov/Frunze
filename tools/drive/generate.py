"""Build departure directions from a baked Frunze survey, offline.

Run after tools/unity_sync.py. C++20 does the pose search, Python prepares
the road/obstacle fields and validates the results before replacing the file.
"""
import argparse
import gzip
import json
import math
import os
from pathlib import Path
import shlex
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
from shapely import LineString, Point, Polygon, STRtree

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
SURVEY = PROJECT / 'Unity/Frunze/Assets/Frunze/Survey'
SIZE, SPAN = 2800, 1120
RES = SPAN / SIZE

# Match VehicleSpec in World/Vehicles.cs. Half length, half width, half wheelbase.
BODIES = {
    'City': (1.981, .838, 1.228), 'Liftback': (2.331, .906, 1.371),
    'Estate': (2.343, .907, 1.388), 'SUV': (2.283, .941, 1.348),
    'Saloon': (2.326, .915, 1.375), 'Wagon': (2.28, .866, 1.39),
    'Crossover': (2.235, .915, 1.34), 'Compact': (2.022, .866, 1.223),
    'Courier': (2.368, .915, 1.45),
}
RADII = {'Signal': .19, 'Crossing': .08, 'Parking': .08, 'Stop sign': .11,
         'Bin': .24, 'Flag': .09, 'Dumpster': .72, 'Lot light': .15}


def xy(item):
    return item['x'], item['y']


def points(shape):
    return list(map(xy, shape['p']))


def geometry(folder, data):
    rim = points(data['bounds'])
    initial, cars, shapes, obstacles = [], [], [], []

    extent = Polygon(rim).envelope.buffer(5)

    def add(seq, tag, opened=False, radius=0, owner=-1):
        if len(seq) == 1:
            body = Point(seq[0])
        else:
            body = LineString(seq) if opened else Polygon(seq)
        if not extent.intersects(body):
            return
        shapes.append(body.buffer(radius, quad_segs=4) if radius else body)
        obstacles.append((owner, tag.replace(' ', '_'), int(opened), radius, seq))

    for group in data['groups']:
        name = group['key']
        for row in group['items']:
            x, y = xy(row)
            scale = row['scale']
            if name not in BODIES:
                tree = name.startswith('Tree') and scale['y'] > .29
                radius = RADII.get(name, .19 * scale['y'] if tree else 0)
                if radius:
                    add([(x, y)], name, radius=radius)
                continue
            along, across, axle = BODIES[name]
            a = -math.radians(row['yaw'])
            length = (along - .105) * scale['x']
            width = (across - .045) * scale['z']
            c, s = math.cos(a), math.sin(a)
            corners = [(x + u*c - v*s, y + u*s + v*c)
                       for u, v in [(-length,-width), (length,-width),
                                    (length,width), (-length,width)]]
            cars.append(Polygon(corners))
            initial.append((name, x, y, a, length, width, axle*scale['x']))

    # Replace provisional parking boxes with the individual car hulls used in Play.
    index, seen = STRtree(cars), []
    for solid in data['solids']:
        pts = points(solid)
        if len(pts) == 4:
            centre = Polygon(pts).envelope.centroid
            i = index.nearest(centre)
            if cars[i].centroid.distance(centre) < .01:
                seen.append(i)
                continue
        add(pts, 'solid')
    if sorted(seen) != list(range(len(cars))):
        raise RuntimeError('Parked models and their survey boxes must match one to one')
    for fence in data['walls']:
        add(points(fence), 'fence', True, .06)
    for channel in data['channels']:
        add(points(channel), 'river')
    for a, b in zip(rim, rim[1:] + rim[:1]):
        add([a, b], 'edge', True)
    for i, car in enumerate(cars):
        add(list(car.exterior.coords)[:-1], 'bay', owner=i)

    with (folder/'geometry.txt').open('w') as out:
        print(len(rim), len(obstacles), len(initial), file=out)
        for p in rim:
            print(*p, file=out)
        for car in initial:
            print(*car, file=out)
        for owner, name, opened, radius, pts in obstacles:
            print(owner, name, opened, radius, len(pts),
                  ' '.join(f'{x} {y}' for x, y in pts), file=out)
        # Keep the continuous, directed polylines alongside the coarse
        # distance field. A pixel can straddle the bend between two lanes.
        print(len(data['routes']), file=out)
        for lane in data['routes']:
            pts = points(lane)
            print(len(pts), ' '.join(f'{x} {y}' for x, y in pts), file=out)
    return rim, shapes, initial


def fields(out, data, rim, shapes):
    def pixels(seq, scale=1):
        return [((x + SPAN/2)*scale/RES - .5, (SPAN/2 - y)*scale/RES - .5)
                for x, y in seq]

    def fine(seq):
        return [(round(x), round(y)) for x, y in pixels(seq, 2)]

    # Two distance samples per axis. Exact checks in plan.cpp still use
    # polygon intersections against each pose along the turning circle.
    mask = Image.new('L', (2*SIZE, 2*SIZE))
    pen = ImageDraw.Draw(mask)
    pen.polygon(fine(rim), 1)
    for shape in shapes:
        if isinstance(shape, LineString):
            pen.line(fine(shape.coords), 0)
        else:
            pen.polygon(fine(shape.exterior.coords), 0)
    raw = distance_transform_edt(np.asarray(mask)).astype(np.float32) * (RES/2)
    clear = raw.reshape(SIZE, 2, SIZE, 2).mean((1, 3))
    clear.tofile(out/'clear.bin')
    del raw, mask, pen

    # Two directed Frunze carriageways. Require the vehicle to join
    # the avenue inside the original survey, beyond the new road section.
    end = Image.new('L', (SIZE, SIZE))
    for i, lane in enumerate(data['routes']):
        ImageDraw.Draw(end).line(pixels(points(lane)), fill=i+1, width=3)
    target = np.array(end)
    target[clear < 2.7] = 0
    target[int((SPAN/2 + 170)/RES):] = 0
    target.tofile(out/'target.bin')

    centre, streets = (Image.new('L', (SIZE, SIZE)) for _ in range(2))
    world = json.loads(gzip.decompress((PROJECT/'assets/world.json.gz').read_bytes()))
    for width, pts, name, *_ in world['roads']:
        if width < 3.3:
            continue
        ImageDraw.Draw(streets).line(pixels(pts), 1, width=round(width/RES))
        if name == 'Ярославская улица' and pts[0][0] > 359:
            pts = LineString(pts).offset_curve(1.64).coords
        # The avenue has three lanes on this section. The mapped centre
        # is also the centre of the through lane.
        ImageDraw.Draw(centre).line(pixels(pts), 1)

    street = np.asarray(streets) > 0
    field = Image.open(SURVEY/'field.png').resize((SIZE, SIZE), Image.Resampling.NEAREST)
    surface = np.asarray(field.getchannel(1)) <= 1
    paved = np.asarray(field.getchannel(2)) < 80
    penalty = np.where(street & surface, 1, np.where(surface, 1.43,
                       np.where(street, 3.1, 10.5))).astype(np.float32)
    penalty += np.clip((3.01-clear)*.63, 0, 1.87)
    dist = distance_transform_edt(np.asarray(centre) == 0)*RES
    penalty += np.minimum(2.4, dist**1.45*.46)*street
    # Once on the inbound approach, track the centre lane. A route along
    # either dashed line would make the cue ambiguous to a driver.
    y, x = np.ogrid[:SIZE, :SIZE]
    through = (y > int((SPAN/2 + 164)/RES)) & (x > int((SPAN/2 + 200)/RES))
    penalty += np.minimum(6., np.maximum(0.,dist-.22)*1.6)*through*street
    penalty[~street] += .34
    penalty[~paved & surface] += 2.8
    penalty[~surface] += 9.2
    penalty.tofile(out/'penalty.bin')


def collect(out, initial):
    records, distances, changes = [], [], []
    for i, start in enumerate(initial):
        lines = (out/f'{i}.txt').read_text().splitlines()
        idx, model, n, step, _, axle, *_ = lines[0].split()
        if int(idx) != i or model != start[0] or len(lines) != int(n)+2:
            raise RuntimeError(f'Wrong route for car {i}')
        poses = [line.split() for line in lines[1:]]
        commands = ''.join(str(int(turn)+2+(5 if int(sign)<0 else 0))
                           for _, _, _, sign, turn, _ in poses[1:])
        records.append(' '.join([idx, model, *poses[0][:3], axle, step, *poses[-1][:3], commands]))
        distances.append(float(step)*int(n))
        changes.append(1 + sum(a != b for a, b in zip(commands, commands[1:])))
    print(f'{len(records)} bays, {sum(distances)/1000:.2f} km, median {np.median(changes)} controls')
    return '\n'.join(records)+'\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--output', type=Path, default=HERE/'exits.txt')
    args = parser.parse_args()
    data = json.loads(gzip.decompress((SURVEY/'District.bytes').read_bytes()))
    with tempfile.TemporaryDirectory(prefix='frunze-drive-') as temp:
        folder = Path(temp)
        out = folder/'route'
        out.mkdir()
        rim, shapes, initial = geometry(folder, data)
        fields(out, data, rim, shapes)
        compiler = shlex.split(os.environ.get('CXX', 'c++'))
        program = folder/'plan'
        subprocess.run([*compiler, '-std=c++20', '-O3', '-pthread',
                        str(HERE/'plan.cpp'), '-o', str(program)], check=True)
        subprocess.run([str(program), str(args.workers)], check=True, cwd=folder)
        records = collect(out, initial)
    args.output.write_text(records, encoding='ascii')


if __name__ == '__main__':
    main()

