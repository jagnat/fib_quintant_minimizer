import megamu.mesh.*;
import java.util.*;

Voronoi test;

int numInner = 75;
int numOuter = 80;
int numCells = 90;
int total = numInner + numOuter + numCells;

float[][] points = new float[total][2];
float outerRad = 450;
int radSym = 5;
float angOffs = 0;

void setup() {
  size(1000, 1000);
  int pointIdx = 0;
  
  // Phyllotaxis Generation
  for (int i = 1; i < total; i += radSym) {
    float f = i / float(total);
    float a = i * 0.809016994;
    float dist = f * outerRad;
    for (int j = 0; j < radSym; j++) {
      float newA = a + (j / float(radSym));
      points[pointIdx][0] = cos(newA * TWO_PI) * dist;
      points[pointIdx][1] = sin(newA * TWO_PI) * dist;
      pointIdx += 1;
    }
  }
  test = new Voronoi(points);
}

void draw() {
  background(15);
  translate(width / 2, height / 2);
  
  MPolygon[] allRegions = test.getRegions();
  ArrayList<PVector> targetQuintantVertices = new ArrayList<PVector>();

  // Iterate through specified cell range
  for (int i = numInner; i < numInner + numCells; i++) {
    float angle = atan2(points[i][1], points[i][0]);
    int qIdx = getQuintant(angle);
    
    float[][] coords = allRegions[i].getCoords();
    
    if (qIdx == 0) {
      // HIGHLIGHT: This cell is in our target quintant
      fill(0, 255, 150, 100); 
      stroke(0, 255, 150);
      strokeWeight(2);
      for (float[] p : coords) targetQuintantVertices.add(new PVector(p[0], p[1]));
    } else {
      // DIM: Other cells in the range
      noFill();
      stroke(60);
      strokeWeight(1);
    }
    
    // Draw the Voronoi Cell
    beginShape();
    for (float[] p : coords) vertex(p[0], p[1]);
    endShape(CLOSE);
  }

  // Calculate and Draw MABB only for the highlighted cells
  if (targetQuintantVertices.size() > 0) {
    drawSingleMABB(targetQuintantVertices);
  }

  // Draw Radial Dividers
  stroke(255, 50);
  strokeWeight(1);
  for (int i = 0; i < radSym; i++) {
    float ang = (i / float(radSym)) * TWO_PI + angOffs;
    line(0, 0, cos(ang) * outerRad, sin(ang) * outerRad);
    
    // Label the active Quintant (0)
    if(i == 0) {
      fill(255, 100);
      text("QUINTANT 0", cos(ang + PI/radSym)*200, sin(ang + PI/radSym)*200);
    }
  }
}

int getQuintant(float angle) {
  float normAngle = (angle - angOffs) % TWO_PI;
  if (normAngle < 0) normAngle += TWO_PI;
  float step = TWO_PI / radSym;
  return floor(normAngle / step) % radSym;
}

void drawSingleMABB(ArrayList<PVector> pts) {
  List<PVector> hull = getConvexHull(pts);
  float minArea = Float.MAX_VALUE;
  PVector[] bestBox = new PVector[4];

  for (int i = 0; i < hull.size(); i++) {
    PVector p1 = hull.get(i);
    PVector p2 = hull.get((i + 1) % hull.size());
    float angle = atan2(p2.y - p1.y, p2.x - p1.x);

    float minX = Float.MAX_VALUE, maxX = -Float.MAX_VALUE;
    float minY = Float.MAX_VALUE, maxY = -Float.MAX_VALUE;

    for (PVector p : hull) {
      float rx = p.x * cos(-angle) - p.y * sin(-angle);
      float ry = p.x * sin(-angle) + p.y * cos(-angle);
      minX = min(minX, rx); maxX = max(maxX, rx);
      minY = min(minY, ry); maxY = max(maxY, ry);
    }

    float area = (maxX - minX) * (maxY - minY);
    if (area < minArea) {
      minArea = area;
      bestBox[0] = rotatePoint(minX, minY, angle);
      bestBox[1] = rotatePoint(maxX, minY, angle);
      bestBox[2] = rotatePoint(maxX, maxY, angle);
      bestBox[3] = rotatePoint(minX, maxY, angle);
    }
  }

  // Draw the MABB
  stroke(255, 255, 0); 
  strokeWeight(3);
  noFill();
  beginShape();
  for (PVector p : bestBox) vertex(p.x, p.y);
  endShape(CLOSE);
  
  // Metadata for KiCad planning
  fill(255, 255, 0);
  textSize(16);
  text("PCB Footprint Area: " + nf(minArea, 0, 2) + " units²", -width/2 + 20, height/2 - 40);
}

// Helper: Point Rotation
PVector rotatePoint(float x, float y, float angle) {
  return new PVector(x * cos(angle) - y * sin(angle), x * sin(angle) + y * cos(angle));
}

// Convex Hull Helper
List<PVector> getConvexHull(ArrayList<PVector> pts) {
  int n = pts.size();
  if (n <= 3) return pts;
  Collections.sort(pts, (a, b) -> a.x != b.x ? Float.compare(a.x, b.x) : Float.compare(a.y, b.y));
  List<PVector> hull = new ArrayList<>();
  for (PVector p : pts) {
    while (hull.size() >= 2 && crossProduct(hull.get(hull.size()-2), hull.get(hull.size()-1), p) <= 0) hull.remove(hull.size()-1);
    hull.add(p);
  }
  int lowerSize = hull.size();
  for (int i = n - 2; i >= 0; i--) {
    PVector p = pts.get(i);
    while (hull.size() > lowerSize && crossProduct(hull.get(hull.size()-2), hull.get(hull.size()-1), p) <= 0) hull.remove(hull.size()-1);
    hull.add(p);
  }
  hull.remove(hull.size()-1);
  return hull;
}

float crossProduct(PVector a, PVector b, PVector c) {
  return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
}

// --- NEW JSON EXPORT FUNCTION ---
void exportJSON() {
  MPolygon[] allRegions = test.getRegions();
  float maxDist = 0;
  ArrayList<Integer> activeIndices = new ArrayList<Integer>();

  // Find maxDist within Quintant 0 for normalization
  for (int i = numInner; i < numInner + numCells; i++) {
    float angle = atan2(points[i][1], points[i][0]);
    if (getQuintant(angle) == 0) {
      activeIndices.add(i);
      float[][] coords = allRegions[i].getCoords();
      for (float[] p : coords) {
        float d = mag(p[0], p[1]);
        if (d > maxDist) maxDist = d;
      }
    }
  }

  if (maxDist == 0) return;
  float scale = 1.0 / maxDist;

  JSONArray jsonRoot = new JSONArray();
  for (int i : activeIndices) {
    JSONObject cell = new JSONObject();
    cell.setFloat("centerY", points[i][1] * scale);
    cell.setFloat("centerX", points[i][0] * scale);
    
    JSONArray verts = new JSONArray();
    float[][] coords = allRegions[i].getCoords();
    for (float[] p : coords) {
      JSONObject v = new JSONObject();
      v.setFloat("x", p[0] * scale);
      v.setFloat("y", p[1] * scale);
      verts.append(v);
    }
    cell.setJSONArray("vertices", verts);
    jsonRoot.append(cell);
  }

  saveJSONArray(jsonRoot, "data/quintant_cells.json");
  println("Exported " + activeIndices.size() + " cells to JSON. Normalized to max radius: " + maxDist);
}

void keyPressed() {
  if (key == 'a') angOffs += 0.02;
  if (key == 'd') angOffs -= 0.02;
  if (key == 's' || key == 'S') exportJSON(); // Press 'S' to save
}
