"""Leskova and Ilyinsky Lane, local survey coordinates in metres.

The survey supplies the terrain datum, outline, original roof polygons and
entry slabs. Reconstruct the façade openings before the common Blender bake
so it can fit its frames and compute the same contact shading on both meshes.
See leskova_evidence.md for the photographs and limits of interpretation.
"""
from math import atan2, cos, sin, dist, ceil
from random import Random

import numpy as np

import details
from details import (span, strip, square_frame, FRAME, TAR, SKIN, ENAMEL,
                     TILED_PANEL, MOSAIC, GALVANISED)
import openings


SHORT, LONG = 95867597, 95867575
TOWER, LANE, SITE = 169317900, 109972592, 920041902
IDS = {SHORT, LONG, TOWER, LANE, SITE}
WINGS = {SHORT, LONG}


def _local(b, k, xy):
    """Right and inward distances in a wall's own plane."""
    a, e = b['outline'][k], b['outline'][(k + 1) % len(b['outline'])]
    u, v = (np.array(e) - a) / dist(a, e)
    return ((xy - a) @ np.array(((u, -v), (v, u)))).T


def _join(shell, more):
    """Append only. Source roof triangles keep their exported loop indices."""
    start = len(shell.verts)
    shell.verts.extend(more.verts)
    shell.uv.extend(more.uv)
    shell.colors.extend(more.colors)
    shell.tags.extend(more.tags)
    shell.faces.extend(tuple(i + start for i in face) for face in more.faces)


def _source(b, p, uv, col, norm, offsets, starts, tri, keep, cuts):
    """Reindex each surviving source triangle exactly once. Wall fragments
    are axis-aligned quads with their original colours, orientation and UVs.
    """
    keep[list(cuts)] = False
    vertices = np.repeat(keep, np.diff(offsets))
    triangles = np.repeat(keep, np.diff(starts))
    indices = (np.cumsum(vertices) - 1)[tri[triangles]]
    faces = np.diff(offsets)[keep]
    xyz, tex, tint, normal = p[vertices], uv[vertices], col[vertices], norm[vertices]
    if cuts:
        patches = [(i, q, r) for f, holes in cuts.items()
                   for i, j in [(offsets[f], offsets[f+1])]
                   for q, r in openings.rectangles(p[i:j], uv[i:j], holes)]
        src = np.repeat([i for i, _, _ in patches], 4).astype(int)
        extra = np.arange(len(patches))[:, None, None] * 4 + len(xyz)
        extra = extra + np.array(((0, 1, 2), (0, 2, 3)))
        indices = np.vstack((indices, extra.reshape(-1, 3)))
        faces = np.r_[faces, np.full(len(patches), 4)]
        xyz = np.vstack((xyz, np.asarray([v for _, v, _ in patches]).reshape(-1, 3)))
        tex = np.vstack((tex, np.asarray([t for _, _, t in patches]).reshape(-1, 2)))
        tint = np.vstack((tint, col[src]))
        normal = np.vstack((normal, norm[src]))
    xyz[:, 2] += b['base']
    return (xyz, tex, tint, normal, np.r_[0, faces.cumsum()],
            np.r_[0, (faces-2).cumsum()], indices)


def _deck(shell, b):
    """Continuous felt roll direction across the original roof tessellation."""
    k = {SHORT: 1, LONG: 1, TOWER: 7, SITE: 2}.get(b['id'], 0)
    for i, face in enumerate(shell.faces):
        if (shell.tags[i] == TAR or
            (shell.tags[i] == 5 and shell.colors[i] in ((105, 103, 100), (85, 84, 84)))):
            xyz = np.array([shell.verts[v] for v in face])
            if np.ptp(xyz[:, 2]) > .003:
                continue
            shell.tags[i] = TAR
            shell.colors[i] = (99, 98, 95)
            for v, coord in zip(face, _local(b, k, xyz[:, :2]).T):
                shell.uv[v] = coord


def _housing(b, p, uv, col, norm, offsets, starts, tri, base, kit):
    key = b['id']
    if key == TOWER:
        p, uv, col, norm, offsets, starts, tri = _court_lights(b, p, uv, col, norm, offsets, starts, tri, kit)
    first = offsets[:-1]
    c = col[first]
    tags = c[:, 3]
    corner, other = p[first], p[first+1]
    centres = (corner + other) * .5
    h = p[first+2, 2] - corner[:, 2]
    z = corner[:, 2]
    w = np.linalg.norm(other - corner, axis=1)
    keep = np.ones(len(first), bool)

    def colour(ink):
        return np.all(c[:, :3] == tuple(bytes.fromhex(ink)), axis=1)

    # Remove the old flat four-sided imitation jamb. Physical returns and
    # real sloping sill faces now connect the inset pane to each wall.
    keep[colour('bcb9ae') & (tags == 0)] = False

    def retire_window(mask):
        for i in np.flatnonzero(mask & (tags == 12)):
            keep[i-1:i+1] = False
            # A punched opening has one shadow face and optional original sill.
            j = i+1
            while j < len(first) and (colour_sill[j] or not keep[j]):
                keep[j] = False
                j += 1

    colour_sill = ((tags == 19) & colour('c1c1b8')) | ((tags == 19) & colour('96968f'))
    if key == TOWER:
        # The third stair hall opens into the deep inside corner. Use the
        # first-floor bay below its stair lights. Keep all structural planes.
        x, y = _local(b, 15, centres[:, :2])
        L = dist(*b['outline'][15:17])
        retire_window((abs(x-L*.5) < .08) & (abs(y) < .2) & (z < 2.0))
    if key == LANE:
        # Remove the two strips hidden in the centre piers of the source.
        # At the apex a high light replaces a blue overlay on a short window.
        retire_window(abs(h - 1.391) < .0003)
        keep[colour('3f4a52') & (tags == 14)] = False
        windows = (tags == 12) & (abs(h - 1.32) < .0004)
        for i in np.flatnonzero(windows):
            axis = (other[i] - corner[i])[:2] / w[i]
            ids = np.arange(offsets[i-1], offsets[i+1])
            p[ids, :2] += .167 * np.array((-axis[1], axis[0]))
            if z[i] > 18:
                ids = ids[p[ids, 2] > z[i]+1]
                p[ids, 2] += 1.302
        # Remove the old projecting sills on those six windows per side.
        for i in np.flatnonzero(windows):
            j = i+1
            while j < len(first) and (colour_sill[j] or not keep[j]):
                keep[j] = False
                j += 1
        # Thin horizontal decorative strips cross the ground floor lights.
        # Replace them with stopped bands between the real window returns.
        keep[colour('705649') & (tags == 6)] = False

    _tune_housing(b, p, col, offsets, keep)

    # The same opening algorithm treats tiled panel faces as structural
    # layers here. Material codes on the original survey remain untouched.
    structural = col.copy()
    structural[structural[:, 3] == 23, 3] = 5
    structural[first[~keep], 3] = 0
    reveals = kit['Form']()
    cuts = openings.cut(reveals, p, structural, offsets)
    if key in WINGS:
        col[col[:, 3] == 23, 3] = TILED_PANEL
        def material(selection, finish):
            col[np.repeat(selection, np.diff(offsets)), 3] = finish
        material((tags == 5) & (colour('bfaa77') | colour('65594c')), MOSAIC)
        # Clean folded aprons outnumber heavily weathered sheets in the
        # April street view. Give each balcony a consistent finish.
        apron = (tags == 19) & (abs(h-1.13) < .0005)
        sheet = colour('c0b7a5') | colour('c5c1b4') | colour('a69d8e')
        material(apron & sheet, GALVANISED)
        material(apron & ~sheet, 7)
    shell, d = base(b, *_source(b, p, uv, col, norm, offsets, starts, tri, keep, cuts))
    if key in WINGS:
        # The common trim pass adds door hardware and defaults the metal
        # to grey. Retain each original warm finish on its own door leaf.
        leaves = (tags == 19) & (abs(w-1.46) < .002) & (abs(h-2.102) < .002)
        paint = {tuple(p[first[i], :2]): tuple(c[i, :3]) for i in np.flatnonzero(leaves)}
        for i, material_id in enumerate(shell.tags):
            if material_id == details.CAST:
                a = tuple(shell.verts[shell.faces[i][0]][:2])
                if a in paint:
                    shell.colors[i] = paint[a]
    shell.openings = reveals.openings
    _join(shell, reveals)
    return shell, d


def retrofit(b, p, uv, col, norm, offsets, starts, tri, base, kit):
    """Return the always-visible structure and the separate close-up mesh."""
    key = b['id']
    if key not in IDS:
        raise ValueError(f'No Leskova pass for way {key}')
    p = p.astype('d')
    p[:, 2] -= b['base']
    col = col.copy()
    prepare = _site if key == SITE else _housing
    shell, d = prepare(b, p, uv, col, norm, offsets, starts, tri, base, kit)
    _deck(shell, b)
    if key == SITE:
        _worksite_roof(shell, d, b)
    else:
        _fittings(shell, d, b)
    return shell, d

# --- Former building site, Leskova ----------------------------------------

def _rough_hole(s, d, x, z, w, h, treatment, rng, prominent, width):
    """Exposed inner returns, rough sill and a paired steel frame or an
    unglazed room. Keep the dark void well behind the edge of a missing pane.
    The basement row has shorter recesses and no commercial glazing.
    """
    empty = treatment == 'void'
    cellar = treatment == 'cellar'
    depth = (rng.uniform(.87, 1.48) if empty else .417 if cellar else .164)
    l, r, t = x-w*.5, x+w*.5, z+h
    depth = min(depth, l-.046, width-r-.046)
    tone = '79624c' if empty else '8b7151' if cellar else '76654d'
    s.face([(l, 0, z), (l, depth, z), (l, depth, t), (l, 0, t)], tone, 5)
    s.face([(r, depth, z), (r, 0, z), (r, 0, t), (r, depth, t)], '70614b', 5)
    s.face([(l, 0, t), (l, depth, t), (r, depth, t), (r, 0, t)], '746555', 5)
    s.face([(l, -.051, z-.023), (r, -.051, z-.023), (r, depth, z), (l, depth, z)], '9e9180', 5)
    if empty or cellar:
        s.panel(x, depth, z, w, h, rng.choice(('2c2824', '24231f', '352e25', '2c2a26')))
        if empty:
            # Exposed lintel with a small remnant of mortar at one end.
            d.panel(x, -.009, t, w+.24, .122, 'a19a89', 5)
            if rng.random() < .56:
                d.panel(l+.074, -.01, z-.076, .246, .059, 'a0998c', 5)
        else:
            d.panel(x, -.008, z-.089, w+.094, .068, '86776a', 5)
        kind = 0
    else:
        # The paired panes have a visibly wider centre bar than the outer
        # gasket. Frame and glazing sit back from the exposed insulation.
        shade = rng.choice(('7496b2','6081a2','526e89','6289a7','7893ac','45637b'))
        s.panel(x, depth+.019, z, w, h, '393431', 19)
        for side in (-1, 1):
            s.panel(x+side*(w*.25-.008), depth, z+.059, w*.5-.093, h-.127, shade, 14)
        d.box(x, depth-.015, z+.022, .077, .084, h-.056, '463e34', 19, 11)
        if prominent or z < 8:
            d.box(x, -.046, z-.077, w+.128, .168, .082, '9c8c7d', 5, 27)
            d.box(x, depth-.014, t-.065, w, .082, .056, '4c4238', 19, 33)
            if rng.random() < .22:
                d.panel(x-.03, depth-.063, z+1.027, .033, .134, '948674', 19)
        kind = 14
    s.construction_reveals.append((s.pos(l, -.027, z), (s.c, s.s), w, h, depth+.027, kind))


def _curtain(s, d, x, z, w, h, columns, rows, rng):
    """Recessed blue glass grid framed in unpainted dark metal."""
    bay, rise = w/columns, h/rows
    strip(s, x, -.086, z, w, h, .209, '352e2a', 19)
    for i in range(columns):
        u = x-w*.5+(i+.5)*bay
        for j in range(rows):
            ink = rng.choice(('7297b9', '6d8eb1', '6485a5', '678db0'))
            if j % 3 == 0:
                ink = rng.choice(('a2b5c4', '95a9ba', '93aaba'))
            s.panel(u, -.197, z+j*rise+.019, bay-.022, rise-.036, ink, 14)
    for i in range(columns+1):
        u = x-w*.5+i*bay
        s.box(u, -.228, z, .06, .096, h, '493c35', 19, 11)
        d.box(u-.011, -.282, z, .014, .023, h, '82766a', 19, 11)
    for j in range(rows+1):
        v = z+j*rise
        s.box(x, -.226, v-.018, w, .082, .05, '54483d', 19, 49)
        d.box(x, -.269, v-.018, w, .015, .013, '8a796b', 19, 17)
    strip(d, x, -.163, z-.07, w+.16, .071, .396, '897665', 19)


def _upper_storey(s, d, L, z, H, end, rng):
    # Pale folded fascia with a band of black square voids on the top storey.
    # Posts carried past the openings trace unfinished cladding at the ends.
    n = max(1, round(L/1.344))
    w = L/n
    s.panel(L*.5, .052, z, L, H-z, '383835', 5)
    for j in range(n):
        x = (j+.5)*w
        open_ = j % 3 == 1 and L > 3
        for v, rise in ((z+.009, .917), (z+.96, 1.059), (z+2.051, .96)):
            if open_ and z+.9 < v < z+2:
                s.panel(x, .031, v, w-.055, rise, '232422')
                continue
            colour = rng.choice(('a3acb0', 'a7b2b9', 'aeb8bf', 'b7c0c3', 'a8b2ba'))
            s.panel(x, -.142, v, w-.032, rise, colour if not end else '92999c', ENAMEL)
        s.box(x-w*.5+.012, -.113, z, .04, .207, H-z, '625b54', 19, 11)
    for v in (z-.036, z+.918, z+2.02, H-.08):
        d.box(L*.5, -.101, v, L, .186, .042, '5c5a53', 19, 49)


def _frunze_portico(s, d, x):
    """Second unfinished portico, on the avenue. Its exact dimensions below
    the hoarding are inferred from the existing Leskova landing and stair.
    x is relative to the start of surveyed edge 9, y is negative outside.
    """
    # Full-depth cast landing and ten independent nosings down to the site pad.
    s.box(x, -2.17, -.185, 14.35, 4.66, 2.145, '918779', 5, 31)
    for i in range(10):
        y, top = -4.67-i*.335, .173+.1787*(9-i)
        # Touch at the cheeks without coplanar overlapping side faces.
        inner = -4.5 if i == 0 else y+.1675
        outer = y-(.17 if i == 9 else .1675)
        s.box(x, (outer+inner)*.5, -.184, 6.6, inner-outer, top+.184,
              'a49b8b', 5, 27)
        strip(d, x, y-.165, top-.053, 6.575, .051, .049, '867d6f', 5)
    for side in (-1, 1):
        u = x+side*5.238
        strip(s, u, -4.486, 1.763, 3.722, .196, .193, 'a89f8e', 5)
        for k in range(3):
            d.panel(u-1.567+1.242*k, -4.505, .076, .018, 1.693, '6a5f53', 5)
        d.panel(u, -4.506, .687, 3.773, .026, '746859', 5)
    # The street photographs show two pairs of rectangular posts. Leave
    # their shafts and slab underside visible when the close mesh is culled.
    for a in (-5.37, -3.68, 3.68, 5.37):
        u = x+a
        s.box(u, -3.64, 1.96, .739, .78, 3.24, 'b0a696', 5, 15)
        strip(s, u, -3.642, 1.953, .913, .149, .949, '998f81', 5)
        strip(d, u, -3.643, 5.053, .901, .151, .927, '8d8374', 5)
        for j in range(3):
            v = 2.677+j*1.003
            d.panel(u, -4.038, v, .735, .022, '897866', 5)
            for sign in (-1, 1):
                d.panel(u+sign*.193, -4.039, v+.169, .039, .041, '6a5a49', 5)
    s.box(x, -2.19, 5.2, 15.08, 4.81, .894, '989081', 5)
    s.box(x, -2.19, 6.094, 15.5, 5.09, .186, 'b0aa9d', 5)
    for i in range(12):
        u = x-6.93+i*1.26
        d.box(u, -2.162, 5.159, .086, 4.81, .055, '857a6c', 5)
        d.panel(u, -4.604, 5.232, .026, .85, '766a59', 5)
        for v in (5.392, 5.953):
            d.panel(u+.27, -4.609, v, .043, .045, '726958', 5)
    # Deep unfinished entrance below the glazed middle bay. The recess
    # terminates at dark formwork, offset from the horizontal brace boards.
    for side in (-1, 1):
        u = x+side*2.528
        strip(s, u, .235, 1.953, .365, 3.271, 1.231, '968877', 5)
        strip(s, u, -.158, 1.969, .155, 3.192, .594, 'aca08b', 5)
    s.box(x, .365, 5.147, 4.79, 1.257, .183, '867c66', 5)
    strip(s, x, .522, 1.851, 4.785, .114, 1.02, '787160', 5)
    s.panel(x, .835, 1.945, 4.811, 3.349, '272727')
    for i in (0, 1, 2, 3, 4, 9, 10, 11, 12, 13):
        strip(s, x+(i-6.5)*.335, .736, 1.974, .319, 3.148, .087,
              ('745942', '634833', '735740')[i % 3], 8)
    for v in (2.358, 3.513, 4.927):
        strip(d, x, .651, v, 4.652, .142, .091, '846345', 8)


def _frunze_parapet(s, d, k, width):
    """Concrete fascia in front of the retained roof edge and its caps."""
    x = width*.5
    mid = k == 9
    top = 27.713 if mid else 27.358
    through = k in (5, 7, 11, 13) and s.frunze_vents
    if not through:
        s.box(x, -.133, 25.72, width+.048, .241, top-25.72, 'a09b8e', 5)
    strip(s, x, -.079, top-.022, width+.089, .101, .457, '85847f', 19)
    strip(s, x, -.166, 25.673, width+.083, .133, .281, '777669', 5)
    if mid:
        for sign in (-1, 1):
            strip(s, x+sign*(x-.032), -.079, 27.297, .346, .131, .464, '85847f', 19)
        # Distinct stepped silhouette of the centre bay.
        s.box(x, .018, top-.026, 9.215, .542, 1.479, 'a29f92', 5)
        strip(s, x, .019, top+1.425, 9.351, .118, .623, '85817b', 19)
        for sign in (-1, 1):
            for a in (1.619, 3.769):
                d.panel(x+sign*a, -.263, 25.858, .027, top-24.441, '827e73', 5)
    elif not through and k not in (8, 10):
        for i in range(max(1, round(width/3.4))):
            u = (i+.5)*width/max(1, round(width/3.4))
            s.panel(u, -.268, 26.383, .238, .403, '3c3933')
            strip(d, u, -.285, 26.329, .317, .048, .103, '888077', 19)
            d.panel(u-.088, -.283, 26.382, .047, .393, '675e55', 19)
    if k in (6, 8, 10, 12):
        for side in (-1, 1):
            strip(s, x+side*(x-.052), -.021, top-.028, .521, .127, .521, '85847f', 19)
    for i in range(1, round(width/1.348)):
        u = i*width/round(width/1.348)
        if through:
            # Leave a clean bevel around each aperture instead of continuing
            # a vertical casting joint through the opening.
            d.panel(u, -.26, 25.816, .016, .535, '777366', 5)
            d.panel(u, -.26, 26.925, .016, top-26.966, '777366', 5)
            continue
        d.panel(u, -.26, 25.816, .016, top-25.857, '777366', 5)


def _frunze_wall(s, d, b, k):
    """Frunze elevation. The corner views show three tall glass fronts,
    two cream window fields and seven regular rows below the parapets.
    The old Leskova return at edge 14 meets the last grid here at edge 13.
    """
    L = span(s, b, k)
    span(d, b, k)
    x = L*.5
    rng = Random(SITE+k)
    centre, wing, inset = k == 9, k in (5, 13), k in (7, 11)
    _frunze_parapet(s, d, k, L)
    if wing:
        bays = [x+i*L for i in (-.333, -.161, .161, .333)]
        glass = 5.665
        _curtain(s, d, x, 8.944, glass, 13.821, 5, 12, rng)
        for row in (4, 8, 10):
            for sign in (-1, 1):
                u, v = x+sign*2.492, 8.944+row*13.821/12
                square_frame(s, u, -.272, v+.026, .417, 1.108,
                             .042, .091, '534a3d', 19)
    elif centre:
        bays = [x+i for i in (-6.296, -1.653, 1.653, 6.296)]
        glass = 6.416
        _curtain(s, d, x, 6.305, glass, 16.397, 6, 15, rng)
        # Paired opening lights in alternate rows of the tall centre
        # screen stand proud of the fixed glazing in the winter photograph.
        for row in (4, 8, 12):
            for sign in (-1, 1):
                u, v = x+sign*glass*.25, 6.305+16.397*row/15
                square_frame(s, u, -.272, v+.016, glass/6-.032, 1.059,
                             .064, .097, '3e3932', 19)
                strip(d, u+sign*.392, -.337, v+.412, .024, .206, .053, '726655', 19)
        # Narrow dark band between the large screen and glazed attic.
        strip(s, x, -.139, 22.704, 6.686, .284, .342, '5c5447', 19)
    elif inset:
        # Closer pair at the end nearest the portico.
        bays = [x+(1 if k == 11 else -1)*L*a for a in (-.384, -.202, .117, .395)]
    else:
        bays = []
    # Each uninterrupted field is bounded by real wall openings. Light
    # joints belong to the cream panels, steel rails to the unfilled rows.
    for level in range(-1, 7):
        z = -.371 if level == -1 else 1.86+level*3.49
        top = 25.85 if level == 6 else 1.86+(level+1)*3.49
        h = top-z
        raw = level in (0, 1)
        screen = (wing and 2 <= level <= 5) or (centre and 1 <= level <= 5)
        holes = []
        if centre and level == 0:
            holes.append((x, 1.96, 4.79, 3.265))
        if not centre or level >= 0:
            for j,u in enumerate(bays):
                if centre and j in (1, 2) and level < 6:
                    continue
                if screen and j in (1, 2):
                    continue
                if level < 0:
                    hole = u, .573, 1.147, .645
                elif centre and level == 1:
                    hole = u, 6.414, 1.418, 1.625
                else:
                    hole = u, z+(.66 if level == 6 else .795), 1.418, 1.893
                holes.append(hole)
                _rough_hole(s, d, *hole, 'cellar' if level < 0 else 'paired', rng, True, L)
        # Bound the pale stone piers explicitly. The outer wings are not
        # continuous exposed masonry like the unfinished side elevations.
        if level < 0:
            fields = [(L, '69483a', 6)]
        elif raw:
            fields = [(L, ('866249', '937451')[level], 6 if level == 0 else SKIN)]
        elif inset:
            fields = [(L, rng.choice(('c6bda9', 'c6beac', 'c7beac')), details.TERRACOTTA)]
        elif wing and level < 6:
            fields = [(L*.071, '735d4b', SKIN), (L*.250, 'c1b5a0', details.TERRACOTTA),
                      (L*.75, '756454', SKIN), (L*.929, 'c1b5a0', details.TERRACOTTA),
                      (L, '735d4b', SKIN)]
        elif centre and level == 6:
            fields = [(x-3.184, '6c6257', SKIN), (x+3.184, '9cacb1', ENAMEL),
                      (L, '6c6257', SKIN)]
        else:
            fields = [(L, '796753' if wing else '706357' if centre else '736b61', SKIN)]
        # Cut the whole skin in vertical strips. Short headers and sills
        # keep the shade of the pier to which they belong.
        def patch(a, v, w, height):
            if height < .003 or w < .003:
                return
            l, r = a, a+w
            for stop, tint, finish in fields:
                if stop <= l:
                    continue
                q = min(stop, r)
                if q-l > .002:
                    u = (l+q)*.5
                    s.panel(u, 0, v, q-l, height, tint, finish)
                    if level >= 0:
                        for i in range(1, 5):
                            v0 = z+i*h/5
                            if v+.022 < v0 < v+height-.022:
                                d.panel(u, -.012, v0, q-l, .018,
                                        '998f7d' if finish == details.TERRACOTTA else '544c41', 19)
                l = q
                if l >= r-.001:
                    break
        a = 0
        for u, v, w, height in sorted(holes):
            l = u-w*.5
            patch(a, z, l-a, h)
            patch(l, z, w, v-z)
            patch(l, v+height, w, top-v-height)
            a = u+w*.5
        patch(a, z, L-a, h)
        if level < 0:
            strip(s, x, -.043, 1.538, L, .169, .182, '94836d', 5)
            continue
        # Framing at the returns and the exposed vertical cladding grid.
        steps = max(3, round(L/(1.223 if inset and not raw else .629)))
        for i in range(steps+1):
            u = .062+(L-.124)*i/steps
            if screen and abs(u-x) < glass*.5+.15:
                continue
            if any(abs(u-a) < w*.5+.052 for a, _, w, _ in holes):
                continue
            if inset and not raw:
                d.panel(u, -.016, z, .021, h, '968b79', 19)
            else:
                s.box(u, -.036, z, .052, .123, h, '5d5246', 19, 11)
                if raw and i % 2 == 0:
                    strip(d, u, -.102, z+.589, .124, .103, .093, '806853', 19)
        if not screen:
            strip(s, x, -.051, top-.127, L, .115, .156,
                  'a29681' if inset else '796b5b', 19)
        if centre and level == 6:
            square_frame(s, x, -.094, 22.968, 6.619, 2.674, .086, .188, '544736', 19)
    if centre:
        _frunze_portico(s, d, x)


def _site_wall(s, d, b, k, rng):
    if 5 <= k <= 13:
        return _frunze_wall(s, d, b, k)
    L = span(s, b, k)
    span(d, b, k)
    floor, pitch, H = 1.86, 3.49, 25.85
    z7 = floor+6*pitch
    front = k == 16
    end = k in (14, 18)
    lateral = k in (5, 13, 19)
    exposed = front or end or lateral
    wide = k in (0, 4, 14, 18, 19)
    short = L < 3.62
    count = (0 if short else 3 if end or k in (0, 4) else
             20 if front else 4 if k == 19 else max(1, round(L/3.32)))
    pitch_x = L/max(count, 1)
    centres = [(i+.5)*pitch_x for i in range(count)]
    if end:
        centres = [L*.5+(i-1)*(3.19 if k == 14 else 3.27) for i in range(3)]
    if front:
        # Eight regular openings flank either side of the central grid.
        # On the three lower floors four more pairs sit under the portico.
        step = (L*.5-6.31)/8
        centres = [L*.5+side*(6.31+(i+.5)*step) for side in (-1, 1) for i in range(8)]

    def wall(a, bottom, width, height, holes, ink, finish):
        """One storey at a time avoids long triangles running past windows."""
        stop = a+width
        for x, z, w, h in sorted(holes):
            l, r = x-w*.5, x+w*.5
            if l-a > .002:
                s.panel((a+l)*.5, 0, bottom, l-a, height, ink, finish)
            if z-bottom > .002:
                s.panel(x, 0, bottom, w, z-bottom, ink, finish)
            if bottom+height-z-h > .002:
                s.panel(x, 0, z+h, w, bottom+height-z-h, ink, finish)
            a = r
        if stop-a > .002:
            s.panel((a+stop)*.5, 0, bottom, stop-a, height, ink, finish)

    # Exposed red masonry, slotted vents and a poured slab edge above it.
    holes = []
    for x in centres:
        if front and abs(x-L*.5) < 7.4:
            continue
        h = x, .563, 1.13, .678
        holes.append(h)
        _rough_hole(s, d, *h, 'cellar', rng, exposed, L)
    wall(0, -.371, L, floor+.371, holes, 'a85639', 6)
    strip(s, L*.5, -.035, 1.57, L, .155, .142, 'a89b89', 5)
    if front:
        _curtain(s, d, L*.5, 11.991, 12.40, z7-11.991, 13, 9, rng)
    elif end:
        _curtain(s, d, L*.5, floor+pitch*2+.082, 8.456 if k == 14 else 9.326,
                 4*pitch-.112, 7 if k == 14 else 8, 12, rng)
    elif k == 13:
        _curtain(s, d, L*.5, floor+pitch*2+.11, 6.674, 4*pitch-.198, 6, 12, rng)

    # Through-openings and roll marks in the exposed insulation. Preserve
    # different treatment of the brick wing ends and the outer street wall.
    for level in range(6):
        z = floor+level*pitch
        curtain = (front and level >= 3) or ((end or k == 13) and level >= 2)
        holes = []
        lights = centres
        if front and level < 3:
            lights = centres + [L*.5+j for j in (-4.526, 4.526)]
            if level:
                lights += [L*.5+j for j in (-1.509, 1.509)]
            else:
                holes.append((L*.5, z, 3.61, 3.014))
        if end and level >= 2:
            lights = []
        if k == 13 and level >= 2:
            lights = [x for x in centres if abs(x-L*.5) > 4.128]
        for j, x in enumerate(lights):
            h = x, z+.809, (1.527 if end else 1.417), 1.916
            holes.append(h)
            empty = not exposed and rng.random() < (.153 if k == 2 else .258)
            _rough_hole(s, d, *h, 'void' if empty else 'paired', rng, exposed, L)
        # The narrow red strips on the unfinished ends are exposed masonry,
        # the deeper ochre areas are unprotected insulation.
        bare = wide and level in (1, 4)
        if short:
            ink, finish = 'a45839', 6
        elif bare or k in (0, 4) and level in (2, 3):
            ink, finish = rng.choice(('ae5235', 'a44d32', 'b45b3d')), 6
        else:
            ink = rng.choice(('bb995f', 'c0a16b', 'b79560', 'bda06b', 'bea16c'))
            finish = SKIN
        wall(0, z, L, pitch, holes, ink, finish)
        if curtain and end:
            continue
        strip(s, L*.5, -.037, z+pitch-.164, L, .154, .153,
              'ac9c87' if wide else '9d845d', 5)
        if not wide and not short:
            for a in (.011, .588, 2.802):
                if front and level == 0:
                    for side in (-1, 1):
                        d.box(L*.5+side*(L*.25+1.017), -.039, z+a, L*.5-2.034, .095,
                              .046, '70593e', 19, 49)
                else:
                    s.panel(L*.5, -.022, z+a, L, .046, '70593e', 19)
        if exposed and not short:
            for x in lights:
                # Galvanised anchor clips along the head and sill rails.
                for y in (z+.611, z+2.838):
                    for side in (-1, 1):
                        d.box(x+side*.863, -.046, y-.041, .073, .126, .099,
                              '716151' if side == 1 else '8b745c', 19, 27)

    # Projecting brick wings expose a grid of rails. The western end is
    # more complete and has thick grey slab edges between the red panels.
    if k in (14, 13, 5):
        for i in range(1, round(L/.76)):
            x = i*L/round(L/.76)
            if (k == 14 and abs(x-L*.5) < 4.18) or any(abs(x-v) < .789 for v in centres):
                continue
            s.box(x, -.059, floor, .047, .162, z7-floor, '695b50', 19, 11)
        for i in range(12):
            v = floor+(i+.37)*pitch*.5
            d.box(L*.5, -.099, v, L, .073, .033, '695438', 19, 49)
    if k in (0, 4, 18, 19):
        for i in range(count+1):
            x = .119+i*(L-.238)/count
            if k == 18 and i in (1, 2):
                stop = floor+2*pitch
            else:
                stop = z7
            strip(s, x, -.033, floor, .227, stop-floor, .18, 'aea392', 5)
    if front:
        # Narrow runs of stripped insulation break up the otherwise unbroken
        # mustard field at the flanks of the entrance.
        step = (L*.5-6.31)/8
        for side in (-1, 1):
            for j in range(9):
                x = L*.5+side*(6.31+step*j)
                s.panel(x, -.012, floor, .024, z7-floor, '8f704b', SKIN)
                for lev in range(6):
                    if rng.random() < .61:
                        d.panel(x, -.017, floor+lev*pitch+.737, rng.uniform(.046, .132),
                                rng.uniform(.6, 2.04), '9f4d35', 6)
        for side in (-1, 1):
            for v in (3.71, 17.93, 21.375):
                strip(d, L*.5+side*6.35, -.15, v, .069, .619, .262, '875d45', 19)
    _upper_storey(s, d, L, z7, H, end, rng)
    if L > 3.65:
        for i in range(max(1, int(L/3.41))):
            x = (i+.5)*L/max(1, int(L/3.41))
            s.panel(x, -.161, H+.477, .233, .388, '474440', 19)


def _rough_entry(s, d, b):
    """Surveyed concrete landing, canopy and columns stay in the base mesh."""
    L = span(s, b, 16)
    span(d, b, 16)
    x = L*.5
    # Boarded central portal in a deep unglazed bay. Return the flooring
    # and lintel into the reveal, with the lightest wood near the opening.
    for side in (-1, 1):
        u = x+side*1.945
        strip(s, u, -.301, 1.923, .298, 3.063, .686, 'a5998a', 5)
        strip(s, u, .52, 1.923, .295, 3.063, 1.063, '786652', 5)
        for v in (2.203, 3.769, 4.627):
            d.panel(u-.035, -.652, v, .081, .049, '5c5045', 19)
    strip(s, x, -.235, 4.89, 4.365, .457, .949, 'a59a89', 5)
    strip(s, x, .678, 1.774, 3.649, .179, 1.411, '70685a', 5)
    strip(s, x, .726, 4.829, 3.66, .31, 1.486, '776b57', 5)
    s.panel(x, 1.019, 1.927, 3.637, 2.981, '262421')
    for j in (0, 1, 2, 6, 7, 8, 9):
        strip(s, x-1.591+j*.352, .778, 1.955, .333, 2.911,
              .065, ('6a4e35', '72583c', '62503f')[j % 3], 8)
    for z in (2.419, 3.114, 4.312):
        strip(d, x, .719, z, 3.561, .127, .077, '806447', 8)
    # Formwork breaks, tie holes and hardware on the four exposed posts.
    for off in (-5.37, -3.68, 3.68, 5.37):
        u = x+off
        strip(d, u, -3.647, 1.953, .932, .186, .978, 'aba394', 5)
        strip(d, u, -3.643, 10.715, .894, .14, .931, '988f82', 5)
        for j in range(7):
            height = 2.563+j*1.184
            d.panel(u, -4.038, height, .731, .023, '807667', 5)
            for sign in (-1, 1):
                d.panel(u+sign*.237, -4.038, height+.247, .041, .049, '615b51', 5)
    for j in range(12):
        u = x-6.928+j*1.26
        strip(d, u, -2.162, 10.794, .093, .068, 4.822, '8a8276', 5)
        d.panel(u, -4.609, 10.871, .022, .855, '857b71', 5)
        d.panel(u+.246, -4.61, 11.512, .046, .059, '605c53', 5)
    for j in range(10):
        z = .067+(10-j)*.184
        # Shallow worn lip under the nosing, independent of the collision.
        strip(d, x, -4.697-j*.335, z-.056, 6.589, .051, .065, '8d8478', 5)


def _site(b, p, uv, col, norm, offsets, starts, tri, base, kit):
    """Retain roof triangles, parapets, stair geometry and concrete shell of
    the projecting entrance. Replace the rest of the temporary wall skins.
    """
    first = offsets[:-1]
    lo = np.minimum.reduceat(p[:, 2], first)
    hi = np.maximum.reduceat(p[:, 2], first)
    x, y = _local(b, 16, p[:, :2])
    use = ((abs(x-dist(*b['outline'][16:18])*.5) < 7.8) & (y < .396))
    portico = (np.logical_and.reduceat(use, first) & (col[first, 3] == 5)
               & (hi < 12.111) & (np.minimum.reduceat(y, first) < -1.3))
    deck = (lo > 25.869) & ~np.all(col[first, :3] == (61, 59, 57), axis=1)
    # Two roof boxes projected outside the eastern parapet. Seat all four
    # corners on the roof while keeping the original deck and portico.
    centre = np.add.reduceat(p[:, :2], first) / np.diff(offsets)[:, None]
    access = np.isin(col[first, 3], (5, 6, 7)) & (hi > 26.136)
    for x0, y0, width, shift in ROOF_HUTS:
        if not shift:
            continue
        delta = centre-(x0, y0)
        inside = np.linalg.norm(delta, axis=1) < width*.5+.21
        move = np.repeat(access & inside & deck, np.diff(offsets))
        p[move, :2] += np.array((cos(.568), sin(.568))) * shift
    col[col[:, 3] == 7, 3] = ENAMEL
    parapet = (lo > 25.751) & (hi > 27.15) & (col[first, 3] == 5)
    plinth = np.all(col[first, :3] == (115, 110, 104), axis=1) & (hi < .14)
    # The vent stems start 60 mm below the exposed deck. Their concrete
    # caps, door heads and the access rooms start above it.
    stems = np.all(col[first, :3] == (160, 103, 75), axis=1) & (lo > 25.81)
    # The source shell now includes four concrete screens with open vents.
    # Their lower bands begin below the flat deck. Retain these along with
    # the sill plates. Earlier surveys still have uninterrupted fascia bands.
    vents = np.all(col[first, :3] == (163, 157, 144), axis=1) & (lo > 25.716)
    plates = np.all(col[first, :3] == (117, 109, 97), axis=1) & (lo > 26.3)
    keep = deck | parapet | plinth | portico | stems | vents | plates
    # Original bottom faces sit a few centimetres above the pad. Continue
    # them into grade without altering the measured rise or upper surfaces.
    support = np.repeat(portico, np.diff(offsets))
    p[support & (p[:, 2] < .09), 2] = -.18
    shell, d = base(b, *_source(b, p, uv, col, norm, offsets, starts, tri, keep, {}))
    shell.frunze_vents = bool(vents.any())
    shell.construction_reveals = []
    rng = Random(SITE)
    for k in range(len(b['outline'])):
        _site_wall(shell, d, b, k, rng)
    _rough_entry(shell, d, b)
    return shell, d


# --- Housing ---------------------------------------------------------------

ENTRIES = {
    LONG: ((17, .5, 0), (21, .5, 0), (25, .5, 0), (29, .5, 0)),
    SHORT: ((9, .5, 0), (13, .5, 0)),
    TOWER: ((3, .508, .78), (11, .568, .78)),
    LANE: ((1, .5, 1.329), (3, .5, 1.329)),
}
RED_BAYS = {11: ((.446, 6.731),), 18: ((.381, 4.572), (.875, 4.182))}
OPEN_FLOORS = {2, 3, 5, 6, 9, 10, 13, 14, 16}
ADDITIONAL_OPEN = {11: {1, 4, 7, 8, 11, 12, 15}, 18: {1, 4, 7, 11, 15}}


def _tune_housing(b, p, col, offsets, keep):
    """Work in the survey wall axes, without assuming export face numbers."""
    key = b['id']
    first = offsets[:-1]
    sizes = np.diff(offsets)
    centres = np.add.reduceat(p, first) / sizes[:, None]
    z = centres[:, 2]
    h = p[first+2, 2] - p[first, 2]
    c = col[first]

    def ink(value):
        return np.all(c[:, :3] == tuple(bytes.fromhex(value)), axis=1)

    def paint(selected, value):
        col[np.repeat(selected, sizes), :3] = tuple(bytes.fromhex(value))

    # Existing concrete tread surfaces and collision stay exactly at their
    # original elevations. Extend only the unsupported bottom of each riser.
    step = np.repeat(ink('9b9a94'), sizes) & (p[:, 2] < .04)
    p[step, 2] = -.197
    if key in WINGS:
        paint(ink('d8d7cd') & (c[:, 3] == 23), 'd3d1c8')
        paint(ink('bfaa77'), 'c1ac7d')
        paint(ink('65594c'), '605850')
    elif key == TOWER:
        paint(ink('dbb460'), 'd3ae67')
        paint(ink('bc785e'), 'cf907c')
        for k in (13, 15, 16):
            x, y = _local(b, k, centres[:, :2])
            width = dist(*b['outline'][k:k+2])
            face = (abs(y) < .025) & (x > 0) & (x < width)
            paint(face & ink('dbb460'), 'ded7c7')
        for k in (11, 18):
            a, e = (b['outline']*2)[k:k+2]
            L = dist(a, e)
            x, y = _local(b, k, centres[:, :2])
            # Pale court walls turn into the two banks of curved, open
            # balconies at the gate. Keep the already cut rear doors.
            face = (abs(y) < .06) & (x > 0) & (x < L)
            paint(face & ink('dbb460'), 'dbd2bd')
            for fraction, width in RED_BAYS[k]:
                region = ((abs(x-L*fraction) < width*.5+.046)
                          & (y < -.066) & (y > -1.45)
                          & (z > 3.4) & (z < 50.96))
                # Thin shelf caps, lights in the side returns, old closed
                # panels and front glass will be rebuilt on the rounded slab.
                keep[region & (h < 3.05)] = False
    elif key == LANE:
        # Set the front curtain wall into the brown cheek walls. Its brick
        # back must move farther than the glass, including the roller blinds.
        L = dist(*b['outline'][1:3])
        x, y = _local(b, 1, p[:, :2])
        a, e = b['outline'][1:3]
        tangent = (np.asarray(e)-a)/L
        inward = tangent[::-1]*(-1, 1)
        centre = np.abs(np.abs(x-L*.5)-4.261)
        cheeks = (centre < 2.637) & (y < -.802) & (y > -.82)
        cheeks &= np.repeat(ink('70544a'), sizes)
        p[cheeks, :2] += inward*.146
        screens = (centre < 2.608) & (y < -.829) & (y > -.89)
        screens &= np.isin(col[:, 3], [0, 14])
        p[screens, :2] += inward*.103
        shades = np.repeat((c[:, 3] == 0) & (abs(h-1.703) < .003), sizes)
        col[shades, 3] = ENAMEL

    # Attach tower plates to the front fascia of their extended hoods.
    for k, frac, depth in ENTRIES[key]:
        a, e = (b['outline']*2)[k:k+2]
        L = dist(a, e)
        x, y = _local(b, k, centres[:, :2])
        plate = ink('90918c') | ((c[:, 3] == 11) & (abs(h-.429) < .004))
        u, v = (np.asarray(e) - a) / L
        if key == TOWER:
            mark = plate & (abs(x-frac*L) < .865) & (abs(y+.92) < .039)
            p[np.repeat(mark, sizes)] += (1.597*v, -1.597*u, -.202)


def _intercom(d, x, y, z):
    """Backlit display, key rows, speaker grille and stainless touch key."""
    square_frame(d, x, y, z, .167, .299, .014, .024, '5b5851')
    d.panel(x, y-.018, z+.196, .121, .059, '25433c', 19)
    d.panel(x-.022, y-.021, z+.226, .046, .012, 'a4bea3', 16)
    for i in range(3):
        d.panel(x, y-.017, z+.261+i*.007, .081, .003, '211f1e', 19)
    for j in range(4):
        for i in range(3):
            d.box(x+(i-1)*.039, y-.016, z+.059+j*.032, .027, .012, .024,
                  '989085' if i+j != 5 else '829782', 19, 19)
    d.tube((x, y-.016, z+.033), (x, y-.031, z+.033), .0156, 'b7ac95', 19, 9, caps=True)


def _entrance(s, d, b, k, frac, depth):
    """Retain the source canopy, thresholds and door hinge positions."""
    L = span(s, b, k)
    span(d, b, k)
    x = L*frac
    y = -depth
    _intercom(d, x-.909, y-.19, 1.426)
    # Speaker conduit and a folded outdoor light cover above the doors.
    strip(d, x-.917, y-.022, 1.718, .036, 1.124, .056, '75716a', 19)
    strip(d, x, y-.187, 2.79, .675, .063, .275, '707368', 19)
    for i in (-1, 1):
        strip(d, x+i*.292, y-.185, 2.698, .039, .098, .241, '72716f', 19)
        if b['id'] not in WINGS:
            strip(d, x+i*1.42, y-.78, 2.774, .083, .102, 1.657, '828179', 19)
            strip(d, x+i*1.277, y-.04, 2.025, .152, .269, .075, '64655f', 19)
            for v in (2.074, 2.242):
                d.tube((x+i*1.275, y-.073, v), (x+i*1.275, y-.098, v),
                       .022, '9c9a8b', 19, 6, caps=True)
        for j in (-.37, -1.511):
            height = .495 if j > -1 else .195
            strip(d, x+i*1.14, y+j, height, .123, .039, .129, '6a6962', 19)
        d.tube((x+i*1.14, y-.364, .869), (x+i*1.14, y-1.511, .603),
               .024, '5e615e', 19, 6)
        for j in (.652, .938, 1.223):
            a = 1.359-.247*(j-.31)
            d.tube((x+i*1.14, y-j, a-.496), (x+i*1.14, y-j, a),
                   .013, '6b6d66', 19, 5)
    # Existing small stair number panel is a single face in the survey.
    strip(d, x+1.024, y-.085, 2.229, .407, .339, .177, '878678', 19)
    square_frame(d, x+1.024, y-.184, 2.228, .418, .341, .014, .018, 'cbc7b8')
    # Thin grooves and paired non-slip treads, fixed to each actual nosing.
    for j in range(3):
        v = .195+j*.15
        for i in range(2):
            d.panel(x, y-1.612+j*.2895, v-.116+i*.033, 2.348-j*.077, .01, '807970', 5)
        strip(d, x, y-1.519+j*.2895, v+.002, 2.391-j*.076, .009, .034, '696153', 19)
    if b['id'] in WINGS:
        # Recessed notice cases beside alternate doors, with individual
        # paper edges. No apartment names or personal contact information.
        u = x-1.439
        strip(s, u, -.038, 1.379, .862, .687, .12, '586363', ENAMEL)
        square_frame(d, u, -.106, 1.377, .861, .692, .037, .067, '898d88')
        for a, v, w, rise in ((-.252,.173,.219,.326), (.008,.299,.223,.317),
                              (.228,.092,.16,.243), (.245,.391,.208,.223)):
            d.panel(u+a, -.117, 1.372+v, w, rise, 'd6d1bd')
            for l in range(4):
                d.panel(u+a, -.12, 1.373+v+rise-.057-l*.023, w*.774, .006, '8f887d')
    elif b['id'] == TOWER:
        strip(s, x, y-1.651, 3.014, 2.94, .371, .127, 'a3634e', 6)
        strip(s, x, y-1.69, 3.384, 3.126, .067, .244, '777169', 19)
        for side in (-1, 1):
            strip(d, x+side*1.346, y-.852, 3.071, .079, .131, 1.6, '675f58', 19)


def _inner_entry(s, d, b):
    # The gate looks into this re-entrant stair hall. Use a flush threshold
    # and a high cantilever so the original pedestrian path stays open.
    x = span(s, b, 15)*.5
    span(d, b, 15)
    strip(s, x, -.052, -.051, 1.771, 2.562, .169, '473f38', 19)
    # The blue kerb channel adds 70–128 mm here. Expose the threshold
    # above both surfaces and bed the underside beneath the level pad.
    strip(s, x, -.08, -.09, 1.935, .266, .302, 'a7a197', 5)
    for side in (-1, 1):
        u = x+side*.39
        s.panel(u, -.144, .173, .764, 2.189, '5c5249', ENAMEL)
        s.panel(u, -.152, .965, .543, 1.153, '545955', 14)
        square_frame(d, u, -.167, .945, .612, 1.201, .037, .052, 'aea69b')
        strip(d, u, -.164, .211, .732, .187, .054, '8a857a', 19)
        for v in (.263, 2.087):
            strip(d, u+side*.364, -.17, v, .064, .143, .058, '77736a', 19)
        strip(d, x+side*.066, -.199, .834, .044, .492, .084, 'b6ac97')
    strip(s, x, -.671, 2.643, 3.111, .193, 1.457, 'b7afa1', 5)
    strip(s, x, -.673, 2.817, 3.192, .062, 1.536, '78736a', 19)
    for side in (-1, 1):
        d.tube((x+side*1.388, -.014, 2.078), (x+side*1.388, -1.301, 2.648),
               .037, '5c544b', 19, 6)
    strip(s, x-1.017, -.061, 1.141, .173, .304, .136, '373634', 19)
    _intercom(d, x-1.017, -.135, 1.144)
    strip(s, x+1.11, -.042, 1.982, .47, .331, .112, '837e73', 19)
    s.panel(x+1.11, -.11, 2.002, .42, .285, 'ffffff', 11, 26)
    strip(d, x, -.147, 2.509, .532, .078, .216, 'ecdcb7', 16)


def _court_lights(b, p, uv, col, norm, offsets, starts, tri, kit):
    """Opening up the balconies seen from the inner gate also reveals the
    residential door leading onto each slab. Feed the new doors through the
    same wall and glass operation as all original residential openings.
    """
    f = kit['Form']()
    rng = Random(TOWER)
    normals = []
    for k, floors in ADDITIONAL_OPEN.items():
        L = span(f, b, k)
        for u, width in RED_BAYS[k]:
            for level in sorted(floors):
                z = .77+2.954*level
                f.panel(L*u, -.046, z-.042, width*.6+.116, 2.492, '64605a', 5)
                f.panel(L*u, -.061, z, width*.6, 2.38, 'ffffff', 12, rng.randrange(32, 64))
                normals.extend([(round(127*f.s), round(-127*f.c), 0)]*8)
    index = np.arange(len(f.faces))[:, None, None] * 4 + len(p)
    tris = index + np.array(((0, 1, 2), (0, 2, 3)))
    tint = np.repeat(np.column_stack((f.colors, f.tags)), 4, axis=0).astype('uint8')
    return (np.vstack((p, f.verts)), np.vstack((uv, f.uv)), np.vstack((col, tint)),
            np.vstack((norm, normals)), np.r_[offsets, len(p)+np.arange(4, len(f.verts)+1, 4)],
            np.r_[starts, len(tri)+np.arange(2, 2*len(f.faces)+1, 2)],
            np.vstack((tri, tris.reshape(-1, 3))))


def _round_court(s, d, b, k):
    """Independent curved slabs, pale aprons, rust-red undersides and steel
    rails on the face towards the gate. Keep each floor within the original
    1.23 m projection. A few upper bays retain later glazing.
    """
    L = span(s, b, k)
    span(d, b, k)
    rng = Random(TOWER+k)
    for u, w in RED_BAYS[k]:
        x, a, c = L*u, L*u-w*.5, L*u+w*.5
        profile = [(a, .015), (a, -.594), (a+.145, -.901), (a+.416, -1.106),
                   (x, -1.23), (c-.416, -1.106), (c-.145, -.901), (c, -.594), (c, .015)]
        inner = [(x+(v-x)*.954, y*.918) for v, y in profile]
        for i in range(1, 18):
            z = .63+2.954*i
            is_open = i in OPEN_FLOORS or i in ADDITIONAL_OPEN[k]
            apron = rng.choice(('e0d9c3', 'dfd6bd', 'd8ceb5', 'd7cdb4'))
            s.face([(*point, z-.179) for point in reversed(profile)], '963e2c', 6)
            s.face([(*point, z) for point in profile], '857d70', 5)
            for j, (v, end) in enumerate(zip(profile, profile[1:])):
                def panel(form, bot, high, ink, mat, pt=v, pt2=end):
                    form.face([(*pt, bot), (*pt2, bot), (*pt2, high), (*pt, high)], ink, mat,
                              [(0, bot), (dist(pt, pt2), bot), (dist(pt, pt2), high), (0, high)])
                panel(s, z-.179, z-.003, '9f4d34', 6)
                if i == 17:
                    panel(s, z-.003, z+.096, '8b8378', 19)
                    continue
                panel(s, z-.003, z+.903, apron, 6)
                p0, p1 = inner[j], inner[j+1]
                s.face([(*v, z+.903), (*end, z+.903), (*p1, z+.903), (*p0, z+.903)], '938275', 19)
                if is_open:
                    panel(d, z, z+.9, 'b49978', 6, p1, p0)
                    panel(s, z+1.012, z+1.054, '705b49', 19, p0, p1)
                    if j in (0, 2, 3, 4, 5, 6):
                        strip(d, *p0, z+.89, .031, .153, .032, '7d6751', 19)
                else:
                    panel(s, z+.902, z+2.776, '677376', 14)
                    strip(d, *v, z+.901, .049, 1.86, .05, 'd5d0c3', FRAME)
                if j in (3, 4):
                    # Rolled flashing over the curved leading edge.
                    panel(d, z+.813, z+.871, 'bbae97', 19,
                          (v[0], v[1]-.007), (end[0], end[1]-.007))
        # Flush back edge where the last slab meets the ochre parapet.
        strip(s, x, -.254, 50.831, w-.066, .132, .557, '9c8c76', 19)


def _bay_profiles(s, d, b):
    """Light catches the protruding seams, sill noses and upright gaskets
    even on the white curved glazing. Locate them from actual pane edges so
    half-panels and short return lights have their own axes.
    """
    tower = b['id'] == TOWER
    wing = b['id'] in WINGS
    for face, k, colour in zip(s.faces, s.tags, s.colors):
        if len(face) != 4:
            continue
        if k not in (12, 14, 19, GALVANISED, 6, 7):
            continue
        a, end, top = (s.verts[v] for v in face[:3])
        h, w = top[2]-a[2], dist(a, end)
        if abs(a[2]-end[2]) > .001 or w < .39:
            continue
        screen = ((wing and k in (12, 14) and 1.737 < h < 1.752)
                  or (tower and k == 12 and 1.781 < h < 1.802)
                  or (b['id'] == LANE and k in (12, 14) and 1.813 < h < 1.827))
        metal = wing and k in (7, GALVANISED) and 1.123 < h < 1.135
        curve = tower and k == 6 and 1.118 < h < 1.126
        grille = k == 7 and ((abs(h-.353) < .003 and wing) or (tower and abs(h-.272) < .003))
        if not (screen or metal or curve or grille):
            continue
        d.frame(a[0], a[1], atan2(end[1]-a[1], end[0]-a[0]), a[2])
        if grille:
            square_frame(d, w*.5, -.013, -.012, w+.025, h+.028, .03, .079, '746d63', 19)
            for j in range(4):
                d.box(w*.5, -.022, (j+.65)*h/4, w-.042, .068, .026, '858278', 19, 17)
            strip(d, w*.5, -.049, .012, .031, h-.034, .036, '68655c', 19)
        elif screen:
            if tower and h > 1.79:
                # The curved bank has six flat panels, paired into three
                # windows. A folded central sash joins the split UV cells.
                d.box(.019, -.029, .01, .038, .078, h-.022, 'dad8d0', FRAME, 11)
                d.box(w*.5, -.029, .007, w, .089, .044, 'dad7ce', FRAME, 17)
            elif k == 14:
                d.box(w*.5, -.019, .008, w, .086, .042, 'b9b8b0', FRAME, 17)
                d.box(w-.019, -.018, .031, .048, .068, h-.059, 'c1bfb6', FRAME, 11)
            elif w > 1.81 and a[2] > 12:
                d.box(w*.5, -.021, .002, w, .092, .037, 'cbc6bb', FRAME, 17)
            if w > 2.2 and a[2] < 15:
                d.box(w*.5, -.058, h-.308, w, .057, .048, 'cecbc2', FRAME, 49)
        elif metal:
            if w > 1.8:
                d.box(.045, -.014, .049, .032, .041, 1.063, '949189', 19, 11)
                if a[2] < 15:
                    d.box(w*.5, -.027, .094, w-.04, .052, .046, '938e81', 19, 17)
                    for u in (.14, w-.14):
                        d.panel(u, -.013, .911, .027, .036, '6e6c66', 19)
        elif curve:
            d.box(w*.5, -.035, .094, w, .083, .086, 'b0ac9f', 19, 49)
            if a[2] < 15:
                d.box(w-.021, -.022, .191, .029, .038, .862, 'bdb9ac', 19, 11)



def _wing_details(s, d, b):
    """Recessed stair lights, weather seals and portal joints along the drive."""
    for k, frac, _ in ENTRIES[b['id']]:
        L = span(d, b, k)
        x = L*frac
        left, right = x-4.208, x+1.693
        centre = (left+right)*.5
        strip(d, centre, -1.74, 3.36, right-left+.092, .089, .044, '777269', 19)
        strip(d, centre, -1.688, 3.055, right-left+.041, .044, .054, '8f8a7c', 19)
        for u in (left+.17, right-.138):
            d.panel(u, -.243, .703, .259, 1.736, 'c9c7bc', 5)
            for z in (.443, .709, 2.738):
                strip(d, u, -.249, z, .31, .023, .029, 'a9a496', 19)
        # Closer, rain channel, hinges and a mail slot.
        strip(d, x-.304, -.287, 2.492, .44, .111, .099, '444441', 19)
        d.tube((x-.303, -.329, 2.537), (x+.011, -.21, 2.669), .017, '73766e', 19, 5)
        strip(d, x-.245, -.284, 1.996, .367, .094, .046, '353531', 19)
        strip(d, x-.245, -.317, 2.061, .399, .029, .066, '989791', 19)
        for z in (.731, 1.579, 2.281):
            d.tube((x-.749, -.267, z), (x-.749, -.267, z+.177), .022, '5e584e', 19, 7, caps=True)
        for side in (-1,1):
            u=x+side*L*.411
            square_frame(d, u, -.121, .333, .851, .324, .031, .047, '766e63', 19)
            for j in range(4):
                strip(d, u, -.141, .391+j*.063, .799, .021, .032, '737567', 19)
        # Heavy light-grey reveal rails on both sides of the staircase.
        for level in range(1,12):
            z=.67+level*2.91
            for i in (-1,1):
                strip(d, L*.509+i*1.741, -.041, z+.037,
                      .047, 2.852, .063, 'd5c796', 5)
            if level<5:
                strip(d, L*.509, -.071, z+.722, 1.522, .052, .087, 'a29d8d', 19)
    # On the street side, white and grey enclosures stand beside older
    # sheet-metal aprons. Flush gaskets at the joints stop the chrome
    # strips disappearing between upper floors.
    for k in range(1,len(b['outline'])//2-2,2):
        L=span(d,b,k)
        if L<8:continue
        slots=round(L/3.12)
        u=(slots//2+.5)*L/slots
        for level in range(12):
            z=.67+level*2.91
            d.panel(u,-.022,z+.099,.035,.644,'aa9468',19)
            if level>4:continue
            strip(d,u,-.029,z+.709,2.357,.033,.059,'ad9867',5)


def _tower_end(s,d,b):
    """Narrow aluminium beads between the continuous tiers of end glazing."""
    L=span(d,b,0)
    x=.495*L
    # Six curved sheets across the 8.746 m end. Extra horizontal bands
    # follow the exact same cross-section as the street-facing glazing.
    knots=[(x+4.373*sin(j*.147)/sin(.441), -1.685+4.45*(1-cos(j*.147))) for j in range(-3,4)]
    for j,(a,e) in enumerate(zip(knots,knots[1:])):
        for level in range(17):
            z=.63+level*2.954
            def rail(start,h,y,c):
                d.face([(a[0],a[1]+y,start),(e[0],e[1]+y,start),
                        (e[0],e[1]+y,start+h),(a[0],a[1]+y,start+h)],c,19,
                       [(0,start),(dist(a,e),start),(dist(a,e),start+h),(0,start+h)])
            rail(z+.861,.042,-.067,'8a8c89')
            rail(z+.93,.08,-.077,'696a68')
            if level in (2,4,7,12):rail(z+2.213,.062,-.082,'d6d3c7')
            if not level:
                # Painted yellow brick inset above the deep red footing.
                rail(-.302,.972,-.057,'9c5045')
    # The broad window beside the pickup shop has three casements.
    L=span(d,b,7)
    x=.071*L
    for level in range(17):
        z=1.43+level*2.954
        square_frame(d,x,-.048,z-.045,2.187,1.549,.041,.069,'d9d7ca')
        for j in range(4):
            a=.136*L; e=.261*L-3.08
            d.panel((a+e)*.5,-.049,z-.683+j*.197,e-a,.018,'ada99d',19)
    # Pale back walls and narrow white frames around the two vertical
    # groups of stair lights, as seen from the courtyard gate.
    for k in (11,13,15):
        L=span(d,b,k)
        if k==11:
            for i in (-1,1):
                strip(d,L*.872+i*1.859,-.385,3.578,.066,47.212,.091,'dcd9ca',FRAME)
        else:
            x=L*.5+(-2.19 if k==15 else 2.19)
            for j in range(17):
                z=1.37+j*2.954
                square_frame(d,x,-.041,z-.077,1.299,1.547,.053,.084,'dfdbcf')


def _fittings(s, d, b):
    key = b['id']
    _bay_profiles(s, d, b)
    for k, frac, depth in ENTRIES[key]:
        _entrance(s, d, b, k, frac, depth)
    if key == LANE:
        _lane(s, d, b)
        return
    if key in WINGS:
        _wing_details(s, d, b)
    if key == TOWER:
        _tower_end(s, d, b)
        _inner_entry(s, d, b)
        for k in (11, 18):
            _round_court(s, d, b, k)
    _housing_roof(s, d, b)


def _housing_roof(s, d, b):
    # Keep the service fittings on the membrane, clear of the parapet.
    # The values match ct_leskova21_lift and the two Leskova 23 wings.
    if b['id'] in WINGS:
        for k, frac, _ in ENTRIES[b['id']]:
            x = span(d, b, k)*frac
            details.roof_detail(d, x, 3.904, 37.504, 3.775, 4.822)
        return
    for k, frac, y, w, depth, rise in (
        (3, .508, 10.533, 6.47, 6.56, 2.155),
        (11, .568, 4.891, 6.13, 6.293, 2.155),
        (15, .5, 4.832, 5.647, 5.771, 2.297),
    ):
        x = span(d, b, k)*frac
        H = 52.714
        details.roof_detail(d, x, y, H, w, depth)
        # Rolled metal covers on the shallow pyramidal caps.
        z = H+rise+.029
        for a in (-1, 1):
            for j in range(-3, 4):
                u = j*.801
                t = abs(u)/(w*.5+.118)
                d.tube((x+u, y+a*(depth*.5+.124), z),
                       (x+u, y+a*(depth*.5+.124)*t, z+.584*(1-t)),
                       .019, '848b85', 19, 5)
                t = abs(u)/(depth*.5+.124)
                d.tube((x+a*(w*.5+.118), y+u, z),
                       (x+a*(w*.5+.118)*t, y+u, z+.584*(1-t)),
                       .019, '848b85', 19, 5)
            strip(d, x+a*w*.483, y-depth*.5-.026, H+.19, .085, rise-.309,
                  .078, 'aba99d', 19)
        # A recessed metal service door in the side face.
        side = x+w*.5
        u = y+.093
        d.frame(*d.pos(side,u,0)[:2], atan2(d.s,d.c)+atan2(1,0))
        strip(d, 0, -.021, H+.025, 1.12, 1.952, .059, '5e6057', 19)
        square_frame(d, 0, -.056, H+.026, 1.149, 1.972, .055, .101, '888980')
        strip(d, .37, -.099, H+.967, .184, .048, .063, 'bcbbab', 19)


def _lane(s, d, b):
    """Ilyinsky Lane 21. Five light strips between bronze cover plates,
    stopped masonry bands and a standing-seam hip at the top."""
    H = 22.192
    for k in range(4):
        L = span(s, b, k)
        span(d, b, k)
        mid = L*.5
        # Low dark bands terminate at the two outer ground-floor windows.
        for z in (1.19, 1.99, 2.81, 3.54):
            runs = [(0, L)]
            if k % 2 and z in (1.99, 2.81):
                runs = [(0, mid-8.991), (mid-7.529, mid+7.529), (mid+8.991, L)]
            for a, v in runs:
                strip(s, (a+v)*.5, -.009, z, v-a, .125, .055, '785848', 6)
        # Folded fascia has an actual metal kerb, dark line underneath,
        # spaced footplates to the roof railing and a small edge gutter.
        strip(d, mid, -.462, H-.103, L+.38, .065, .056, '978875', 19)
        strip(d, mid, -.427, H+.115, L+.422, .102, .127, '776e61', 19)
        for j in range(int(L/2)+1):
            strip(d, j*2, .046, H+.132, .095, .066, .103, '685e52', 19)
        if k % 2 == 0:
            # Retain the clean, almost entirely blank buff end elevations.
            for x in (.232, L-.21):
                for level in (1.28, 4.09, 8.21, 12.38, 16.5, 20.78):
                    if x > L*.5:
                        strip(d, x, -.047, level, .112, .066, .108, '71685b', 19)
                        d.tube((x, -.188, level+.033), (x, -.211, level+.033),
                               .017, '9a8d73', 19, 6, caps=True)
            # Cover the projecting end-wall chimney rather than cutting
            # across the roof railing.
            for side in (-1, 1):
                strip(d, mid+side*.429, .67, H+1.31, .057, .203, .871, '685d51', 19)
            strip(d, mid, .67, H+1.523, 1.213, .059, 1.34, '756354', 19)
            continue
        # Seal the dark cavity behind the central gable and carry the
        # brown piers into its white verge. Vertical rail on the upper light.
        strip(s, mid, -.617, H-.516, 1.682, .614, 1.295, '735548', 6)
        strip(s, mid, -.652, H-.084, 3.917, .16, 1.712, '684f45', 6)
        strip(d, mid, -1.392, H-.066, 3.922, .068, .082, 'ddd5c7', 19)
        strip(d, mid, -.016, 20.345, 1.403, .086, .113, 'a19888', 19)
        for side in (-1, 1):
            u = mid+side*1.232
            for j in range(6):
                strip(d, u, -1.246, 3.731+j*2.987, .899, .038, .039, '624b3e', 19)
            # Tie the sloping canopy back to the porch with a closed
            # gable and flashing. The front no longer shows a sky gap.
            for j in range(1, 6):
                dx = side*j*1.733/6
                dz = 4.15-abs(dx)*1.132/1.741
                d.tube((mid+dx, -3.376, dz), (mid+dx, -1.246, dz),
                       .016, '8d8073', 19, 5)
            strip(d, mid+1.73*side, -2.316, 2.986, .061, .088, 2.212, 'd7ceba', 19)
        s.face([(mid-1.681, -3.318, 3.027), (mid+1.681, -3.318, 3.027),
                (mid, -3.318, 4.086)], '725142', 6)
        for j in range(9):
            u = .344*(j-4)
            strip(d, mid+u, -3.343, 3.073, .019, .956-.608*abs(u), .043, '8c6857', 19)
        for j in range(5):
            strip(d, mid, -3.365, 3.368+.049*j, .379-.033*j, .026, .032, '47392d', 19)
        if k != 1:
            continue
        for side in (-1, 1):
            x = mid+side*4.261
            # The front glazing is 0.73 m in front of the brick. The deep
            # bronze uprights are visible as return surfaces in side view.
            for j in range(6):
                u = x+(j-2.5)*.996
                s.box(u, -.784, .687, .087, .169, 21.121, '4f403c', 19, 11)
                d.box(u, -.871, .736, .032, .028, 21.042, '776254', 19, 11)
                if j in (0, 5):
                    strip(s, u+(-.071 if j == 0 else .071), -.389, .066, .083,
                          22.307, .863, '71554a', 6)
            for j in range(7):
                z = .748+2.987*j
                for v, rise in ((z-.059, .112), (z+.867, .073)):
                    s.box(x, -.782, v, 5.136, .134, rise, '57443d', 19, 49)
                    d.box(x, -.847, v+.022, 5.119, .032, .026, '806858', 19, 17)
                # Selective tilt-window frames, latch covers, silicone edges.
                for i in (-2, 0, 2):
                    u = x+i*.996
                    square_frame(d, u, -.781, z+.965, .931, 1.84, .027, .057, '66544c')
                    if (i+2*j+(1 if side < 0 else 0)) % 3 == 0:
                        strip(d, u+.408, -.822, z+1.718, .017, .113, .041, '988879', 19)
                if j in (1, 3, 4):
                    for i in range(9):
                        d.panel(x+.996*side, -.769, z+2.477+.039*i, .834, .021, '96877a', ENAMEL)
            strip(s, x, -.386, .034, 5.194, .305, .978, '584841', 6)
            strip(d, x, -.861, .697, 5.235, .054, .173, '7c6856', 19)
            strip(d, x, -.858, H-.396, 5.225, .1, .198, '5d493c', 19)

    L = span(d, b, 1)
    D = dist(*b['outline'][:2])
    # Two chimney caps and their sheet flashings at the main ridge.
    for side in (-1, 1):
        x, y = L*.5+side*2.803, D*.5
        strip(d, x, y, H+2.292, .949, .129, .913, '614940', 19)
        for sign in (-1, 1):
            for end in (-1, 1):
                strip(d, x+sign*.364, y+end*.326, H+3.362,
                      .041, .238, .041, '5b534b', 19)
            d.face([(x-.576, y, H+3.782), (x+.576, y, H+3.782),
                    (x+.576, y+sign*.582, H+3.571), (x-.576, y+sign*.582, H+3.571)],
                   '775c52', 19)
    # The hips have sheets running in the other direction from the long
    # slopes. Shorten each seam where it meets the diagonal.
    for j in range(1, 16):
        y = D*j/16
        fraction = (min(y, D-y)+.258)/(D*.5+.258)
        for sign in (-1, 1):
            x = L*.5+sign*(L*.5+.305)
            x1 = x-sign*(L*.5-3.085)*fraction
            d.tube((x, y, H+.196), (x1, y, H+.196+2.178*fraction),
                   .016, '8c7161', 19, 4)


ROOF_HUTS = ((-147, 183, 7.4, -1.08), (-213, 146, 7.5, 0),
             (-183, 99, 6.78, 0), (-120, 141, 6.8, 0), (-134, 166, 9.34, -1.61))


def _worksite_roof(s, d, b):
    """Brick access huts and uncapped service shafts, with folded edge
    metalwork, recessed covers, and short door thresholds on the deck."""
    H = 25.91
    for x, y, w, shift in ROOF_HUTS:
        for f in s, d:
            f.frame(x+shift*cos(.568), y+shift*sin(.568), .568)
        for sign in (-1, 1):
            v = sign*3.276
            strip(d, 0, v, H+.013, w+.237, .169, .157, '584e41', TAR)
            strip(d, 0, v, H+.165, w+.21, .063, .141, '888076', 19)
            strip(d, sign*(w*.5+.031), 0, H+.011, .158, .201, 6.633, '584e45', TAR)
            strip(d, sign*(w*.5+.041), 0, H+2.66, .053, .091, 6.739, '7e7a71', 19)
            strip(d, 0, sign*3.309, H+2.658, w+.11, .098, .061, '6e6e69', 19)
        for i in range(2):
            strip(s, 0, -3.61+.164*i, H+.008, 1.88-.133*i, .212*(i+1), .81-.316*i,
                  'a39a8c', 5)
        square_frame(d, 0, -3.302, H+.391, 1.628, 1.954, .063, .092, '5d564a', 19)
        strip(d, .108, -3.326, H+.443, .032, 1.791, .056, '574f42', 19)
        strip(d, -.015, -3.383, H+1.252, .17, .039, .117, '918975', 19)
        for side in (-1, 1):
            for v in (H+.694, H+1.927):
                strip(d, side*.73, -3.375, v, .038, .153, .041, '968474', 19)
        details.louvre(s, d, w*.319, -3.225, H+1.561, .571, .436)
        # A short access ladder folded over the parapet cap.
        x0 = -w*.326
        for off in (-.213, .213):
            d.tube((x0+off, -3.551, H+.381), (x0+off, -3.551, H+2.941),
                   .028, '825d46', 19, 6)
            d.tube((x0+off, -3.551, H+2.913), (x0+off, -3.081, H+2.707),
                   .029, '77533e', 19, 6)
            for v in (.481, 1.673, 2.244):
                strip(d, x0+off, -3.401, H+v, .046, .048, .321, '876048', 19)
        for j in range(8):
            strip(d, x0, -3.558, H+.475+j*.286, .443, .032, .056, '8e6c54', 19)
    for k in (2, 16):
        span(d, b, k)
        for j in range(6):
            x = 6+j*10.5
            strip(d, x, 6, H+.012, 1.336, .117, 1.203, '645e55', TAR)
            strip(d, x, 6, H+1.864, 1.021, .045, .919, '706559', 19)
            for sign in (-1, 1):
                d.panel(x, 6+sign*.531, H+1.369, .867, .343, '453d36', 19, reverse=sign > 0)
                for i in range(3):
                    strip(d, x, 6+sign*.552, H+1.432+.11*i, .852, .046, .061, '7f7466', 19)

