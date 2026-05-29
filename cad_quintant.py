import json
import cadquery as cq
from collections import defaultdict
import math

TOTAL_HEIGHT = 12.0  # Height of the cell walls
WALL_THICKNESS = 1.6 # Thickness of the wall structure
BASE_HEIGHT = 1 # height of the base plate with the led holes
LED_HOLE_DIA = 8  # Diameter for the PL9823 LED hole
MAX_RADIUS = 200 # in mm

PAPER_FRAME_HEIGHT = 1.0

def load_cells():
    try:
        with open("data/quintant_cells.json", 'r') as f:
            cells_data = json.load(f)
    except FileNotFoundError:
        print("ERROR: JSON data file not found. Run the Processing sketch first.")
        exit()
    all_x = [v['x'] for cell in cells_data for v in cell['vertices']]
    all_y = [v['y'] for cell in cells_data for v in cell['vertices']]
    all_rad = [math.sqrt(v['x'] * v['x'] + v['y'] * v['y']) for cell in cells_data for v in cell['vertices']]
    min_x, max_x = min(all_x), max(all_x)
    min_y, max_y = min(all_y), max(all_y)
    max_rad = max(all_rad)
    scale_factor = MAX_RADIUS / max_rad
    print(f"Scale factor: {scale_factor}")
    print(f"min_x: {min_x} max_x: {max_x}")
    print(f"min_y: {min_y} max_y: {max_y}")
    cells = []
    for cell in cells_data:
        scaled_cell = {
            'center': (
                (cell['centerX']) * scale_factor,
                (cell['centerY']) * scale_factor
            ),
            'vertices': [
                ((v['x']) * scale_factor, 
                 (v['y']) * scale_factor)
                for v in cell['vertices']
            ],
        }
        cells.append(scaled_cell)
    return cells

def generate_quintant(cells, offset = 0.0, height = TOTAL_HEIGHT):
    shape = cq.Workplane("XY")
    
    for i, cell in enumerate(cells):
        vertices = cell['vertices']
        cell_shape = cq.Workplane("XY").polyline(vertices).close().offset2D(offset, kind='intersection').extrude(height).translate((0, 0, BASE_HEIGHT))
        # total_shape = total_shape.cut(cell_shape)
        # total_shape = total_shape.cut(led_hole.rotate((0, 0, 0), (0, 0, 1), math.degrees(angle)).translate((cell['center'][0], cell['center'][1], 0)))
        shape = shape.union(cell_shape)
    return shape

def generate_quintant_ordered(cells, offset = 0.0, height = TOTAL_HEIGHT):
    shape = generate_quintant(cells, offset = offset, height = height)
    for i, cell in enumerate(cells):
        radius = 1.0 + i * 0.4
        hole = cq.Workplane("XY").circle(radius).extrude(height + BASE_HEIGHT)
        shape = shape.cut(hole.translate((cell['center'][0], cell['center'][1], 0)))
    return shape

def generate_main_plate():
    led_hole = (
        cq.Workplane("XY")
        .sketch()
        .rect(4.7, 4.7, mode = 'a')
        .rect(2.8, 9, mode = 'a')
        .finalize()
        .extrude(TOTAL_HEIGHT)
        .union(cq.Workplane("XY").rect(8, 1.7).extrude(TOTAL_HEIGHT).translate((0.0, 1.7, 0.0)))
        .union(cq.Workplane("XY").rect(8, 1.7).extrude(TOTAL_HEIGHT).translate((0.0, -1.7, 0.0)))
    )
    
    total_shape = cq.Workplane("XY")
    for i, cell in enumerate(cells):
        vertices = cell['vertices']
        cell_shape = cq.Workplane("XY").polyline(vertices).close().extrude(TOTAL_HEIGHT)
        if i == 0:
            total_shape = cell_shape
        else:
            total_shape = total_shape.union(cell_shape)
    
    for i, cell in enumerate(cells):
        vertices = cell['vertices']
        angle = cell['ledAngle']
        cell_shape = cq.Workplane("XY").polyline(vertices).close().offset2D(-WALL_THICKNESS/2, kind='intersection').extrude(TOTAL_HEIGHT).translate((0, 0, BASE_HEIGHT))
        total_shape = total_shape.cut(cell_shape)
        total_shape = total_shape.cut(led_hole.rotate((0, 0, 0), (0, 0, 1), math.degrees(angle)).translate((cell['center'][0], cell['center'][1], 0)))
    return total_shape

def generate_intersected_quintant(cells):
    expandedQuintant = generate_quintant(cells, offset = WALL_THICKNESS/2, height = TOTAL_HEIGHT)
    regularQuintant = generate_quintant(cells, offset = 0, height = TOTAL_HEIGHT)
    quintant2 = regularQuintant.rotate((0, 0, 0), (0, 0, 1), 72)
    quintant3 = regularQuintant.rotate((0, 0, 0), (0, 0, 1), -72)
    
    
    cellCutQuintant = generate_quintant(cells, offset = -WALL_THICKNESS / 2, height = TOTAL_HEIGHT)
    
    led_hole = (
        cq.Workplane("XY")
        .sketch()
        .circle(LED_HOLE_DIA / 2)
        .finalize()
        .extrude(TOTAL_HEIGHT)
    )
    holes = cq.Workplane("XY")
    for i, cell in enumerate(cells):
        holes = holes.union(led_hole.translate((cell['center'][0], cell['center'][1], 0)))
    
    return expandedQuintant.cut(quintant2).cut(quintant3).cut(cellCutQuintant.translate((0, 0, BASE_HEIGHT))).cut(holes)

def intersection_resolve_test():
    total_shape = cq.Workplane("XY")
    base_quads = [1, 1, 1, 1]
    for j, quadshapes in enumerate(quads):
        total_shape = cq.Workplane("XY")
        for i, cell in enumerate(quadshapes):
            vertices = cell['vertices']
            # cell_shape = cq.Workplane("XY").polyline(vertices).close().offset2D(WALL_THICKNESS/2, kind='intersection').extrude(TOTAL_HEIGHT)
            cell_shape = cq.Workplane("XY").polyline(vertices).close().extrude(TOTAL_HEIGHT)
            if i == 0:
                total_shape = cell_shape
            else:
                total_shape = total_shape.union(cell_shape)
        base_quads[j] = total_shape
    expanded_quads = [1, 1, 1, 1]
    for j, quadshapes in enumerate(quads):
        total_shape = cq.Workplane("XY")
        for i, cell in enumerate(quadshapes):
            vertices = cell['vertices']
            cell_shape = cq.Workplane("XY").polyline(vertices).close().offset2D(WALL_THICKNESS/2, kind='intersection').extrude(TOTAL_HEIGHT)
            # cell_shape = cq.Workplane("XY").polyline(vertices).close().extrude(TOTAL_HEIGHT)
            if i == 0:
                total_shape = cell_shape
            else:
                total_shape = total_shape.union(cell_shape)
        expanded_quads[j] = total_shape
    for j in range(4):
        expanded_quads[j] = expanded_quads[j].cut(base_quads[(j+1)%4]).cut(base_quads[(j-1)%4])
    return expanded_quads


cells = load_cells()

shape_base = generate_quintant_ordered(cells)

# shape = generate_intersected_quintant(cells)
# shape2 = shape.rotate((0, 0, 0), (0, 0, 1), 72)
# shape3 = shape.rotate((0, 0, 0), (0, 0, 1), -72)
# shape4 = shape.rotate((0, 0, 0), (0, 0, 1), 72 * 2)
# shape5 = shape.rotate((0, 0, 0), (0, 0, 1), 72 * 3)

# shapes = intersection_resolve_test()
# shapes2 = generate_quadrants(shapes)

# s0, s1, s2, s3 = shapes2

# stot = s0.union(s1).union(s2).union(s3)

# s333 = generate_main_plate(