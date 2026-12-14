const { bin, stl, gridX, gridY } = require("./bins.js"),
  fs = require("node:fs");
fs.mkdirSync("parts", { recursive: true });
function write(name, tri) {
  fs.writeFileSync("parts/" + name + ".stl", Buffer.from(stl(tri)));
}
for (let x = 1; x <= 5; x++)
  for (let y = 1; y <= 4; y++) write("Bin-" + x + "x" + y, bin(x, y));
function plate(name, n, m, pins = false) {
  const out = [],
    gap = 3;
  for (const [count, size, side] of [
    [n, 1, 1],
    [m, pins ? 1 : 2, -1],
  ]) {
    for (let i = 0; i < count; i++)
      out.push(
        ...bin(
          size,
          2,
          (i - (count - 1) / 2) * (gridX * size + gap),
          side * (gridY + gap / 2),
        ),
      );
  }
  if (pins)
    out.push(...bin(2, 4, (n * gridX + (n - 1) * gap) / 2 + gap + gridX, 0));
  write(name, out);
}
write("Pins-2x4", bin(2, 4));
plate("With-pins", 3, 3, true);
plate("Other-row", 4, 2);
const html = fs.readFileSync("planner.in.html", "utf8");
fs.writeFileSync(
  "Planner.html",
  html.replace("/* BIN_GENERATOR */", () => fs.readFileSync("bins.js", "utf8")),
);
