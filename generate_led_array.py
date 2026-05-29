import json
import math

NUM_QUINTANTS = 5

# Order in which cells are wired within each quintant, by index into the
# 18-element quintant_cells.json array.
# WIRING_ORDER = [11, 7, 3, 0, 4, 8, 12, 16, 17, 13, 9, 5, 1, 2, 6, 10, 14, 15]
WIRING_ORDER = [15, 14, 10, 6, 2, 1, 5, 9, 13, 17, 16, 12, 8, 4, 0, 3, 7, 11]

def load_centers():
    with open("data/quintant_cells.json", 'r') as f:
        cells_data = json.load(f)
    centers = [(cell['centerX'], cell['centerY']) for cell in cells_data]
    return [centers[i] for i in WIRING_ORDER]

def rotate(x, y, degrees):
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    return (x * c - y * s, x * s + y * c)

def main():
    centers = load_centers()

    points = []
    for q in range(NUM_QUINTANTS):
        angle = q * (360.0 / NUM_QUINTANTS)
        for x, y in centers:
            points.append(rotate(x, y, -angle))

    max_rad = max(math.hypot(x, y) for x, y in points)
    points = [(x / max_rad, y / max_rad) for x, y in points]

    lines = [f"#define NUM_LEDS {len(points)}", ""]
    lines.append("const float led_positions[NUM_LEDS][2] = {")
    for x, y in points:
        lines.append(f"\t{{{x:.6f}f, {y:.6f}f}},")
    lines.append("};")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
