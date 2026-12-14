// Millimetres. The same mesh generator supplies the planner and the print plates.
const gridX = 31.1,
  gridY = 28.6,
  wall = 1.26,
  floorZ = 1.2,
  scoop = 8,
  corner = 4,
  height = 22;
const q = Math.PI / 2;
function bin(nx, ny, ox = 0, oy = 0) {
  if (
    !Number.isInteger(nx) ||
    !Number.isInteger(ny) ||
    nx < 1 ||
    nx > 5 ||
    ny < 1 ||
    ny > 4
  )
    throw RangeError("Choose 1–5 columns and 1–4 rows.");
  const a = (gridX * nx) / 2,
    b = (gridY * ny) / 2,
    tri = [];
  let prev, first;
  function ring(inset, r, z) {
    let row = [];
    for (let c = 0; c < 4; c++) {
      const x = ox + (c === 0 || c === 3 ? 1 : -1) * (a - inset - r),
        y = oy + (c < 2 ? 1 : -1) * (b - inset - r);
      for (let i = 0; i <= 12; i++) {
        const t = q * (c + i / 12);
        row.push([x + r * Math.cos(t), y + r * Math.sin(t), z]);
      }
    }
    if (prev)
      for (let i = 0; i < row.length; i++) {
        const j = (i + 1) % row.length;
        tri.push([prev[i], prev[j], row[j]], [prev[i], row[j], row[i]]);
      }
    if (!first) first = row;
    prev = row;
  }
  // Keep the outside nearly square to close the gaps between four adjacent bins.
  ring(0.45, 0.45, 0);
  ring(0, 0.9, 0.45);
  for (let i = 0; i <= 5; i++) {
    let t = (q * i) / 5,
      d = 0.3 * (1 - Math.cos(t));
    ring(d, 0.9 - d, height - 0.3 + 0.3 * Math.sin(t));
  }
  // Roll the inner lip down to the vertical wall.
  for (let i = 0; i <= 6; i++) {
    let t = (q * i) / 6;
    ring(
      wall - 0.55 + 0.55 * Math.sin(t),
      corner + 0.55 * (1 - Math.sin(t)),
      height - 0.55 + 0.55 * Math.cos(t),
    );
  }
  // Quarter-circle sweeps along all four sides, tangent to the flat floor.
  for (let i = 0; i <= 24; i++) {
    let t = (q * i) / 24;
    ring(
      wall + scoop * (1 - Math.cos(t)),
      corner,
      floorZ + scoop * (1 - Math.sin(t)),
    );
  }
  for (let i = 0; i < prev.length; i++) {
    const j = (i + 1) % prev.length;
    tri.push(
      [[ox, oy, 0], first[j], first[i]],
      [[ox, oy, floorZ], prev[i], prev[j]],
    );
  }
  return tri;
}
function stl(tri) {
  const bytes = new ArrayBuffer(84 + 50 * tri.length),
    view = new DataView(bytes);
  view.setUint32(80, tri.length, true);
  let k = 84;
  for (const [a, b, c] of tri) {
    const u = b.map((x, i) => x - a[i]),
      v = c.map((x, i) => x - a[i]);
    const n = [0, 1, 2].map(
      (i) => u[(i + 1) % 3] * v[(i + 2) % 3] - u[(i + 2) % 3] * v[(i + 1) % 3],
    );
    const m = Math.hypot(...n);
    if (!(m > 0)) throw Error("Degenerate triangle");
    for (const x of [...n.map((x) => x / m), ...a, ...b, ...c]) {
      view.setFloat32(k, x, true);
      k += 4;
    }
    k += 2;
  }
  return bytes;
}
if (typeof module !== "undefined") module.exports = { bin, stl, gridX, gridY };
