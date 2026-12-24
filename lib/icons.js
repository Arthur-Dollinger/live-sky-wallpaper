// Icons for the planets, spacecraft and asteroids. Shapes are in units of SCALE pixels; spacecraft are about 26 units wide.
window.ICONS = (() => {
  const TAU = 2 * Math.PI, SCALE = 1.25, made = {};
  // Draws an icon once, then reuses the picture. half: distance from the center to its edge, in units
  function stamp(g, key, [x, y], half, draw, turn = 0, alpha = 1) {
    const k = devicePixelRatio * SCALE, size = 2 * half * SCALE, id = key + k;
    if (!made[id]) {
      const c = made[id] = document.createElement("canvas"), p = c.getContext("2d");
      c.width = c.height = Math.ceil(2 * half * k); p.scale(k, k); p.translate(half, half); draw(p);
    }
    g.save(); g.globalAlpha = alpha; g.translate(x, y); g.rotate(turn); g.drawImage(made[id], -size / 2, -size / 2, size, size); g.restore();
  }
  const disc = (g, x, y, r, color, ry = r, turn = 0) => { g.fillStyle = color; g.beginPath(); g.ellipse(x, y, r, ry, turn, 0, TAU); g.fill(); };
  const ring = (g, rx, ry, turn, color, width, from = 0, to = TAU) => { g.strokeStyle = color; g.lineWidth = width; g.beginPath(); g.ellipse(0, 0, rx, ry, turn, from, to); g.stroke(); };
  const band = (g, y, h, color, r) => { g.fillStyle = color; g.fillRect(-r, y, 2 * r, h); };

  const halo = (g, r, out, color) => { const s = g.createRadialGradient(0, 0, r * .8, 0, 0, out); s.addColorStop(0, color + "55"); s.addColorStop(1, color + "00"); disc(g, 0, 0, out, s); };

  // Each planet: radius, base color, surface details (cut to the disc)
  const PLANETS = {
    Mercury: [5.5, "#a79c90", g => { for (const [x, y, r] of [[-2, -2, 1.3], [1.8, .4, 1.6], [-1.6, 2.6, 1], [2.2, -3, .8]]) { disc(g, x, y, r, "#7d746b"); disc(g, x + .3, y + .3, r * .6, "#91877c"); } }],
    Venus: [8, "#ecd9a6", g => { g.lineWidth = 1.5; for (const [y, c] of [[-5, "#d9b877"], [-1.8, "#f8edcb"], [1.4, "#d3ad6a"], [4.6, "#f3e2b4"]]) { g.strokeStyle = c; g.beginPath(); g.moveTo(-9, y + 2); g.quadraticCurveTo(-2, y - 2.4, 9, y + 1.4); g.stroke(); } }],
    Mars: [7.5, "#cf6a41", g => { disc(g, 1, 1.4, 4.4, "#96452c", 1.7, -.3); disc(g, -3.6, -1.4, 1.8, "#a9502f", 1.1); disc(g, 0, -7.2, 3.6, "#f6ece4", 1.7); disc(g, 0, 7.5, 2.2, "#f0ded2", .9); }],
    Jupiter: [12, "#e6cfae", g => { for (const [y, h, c] of [[-12, 3, "#b39a80"], [-6.6, 2.8, "#b87f54"], [-1.6, 1, "#d8b48b"], [1.4, 3.2, "#a96c45"], [6.6, 1.4, "#c89f78"], [9.2, 3, "#a48c75"]]) band(g, y, h, c, 12); disc(g, 4, 4.6, 3, "#f0dcc0", 2); disc(g, 4, 4.6, 2.3, "#c8492f", 1.4); }],
    Saturn: [8.5, "#e6cd94", g => { for (const [y, h, c] of [[-8.5, 2.6, "#b79d6c"], [-3.6, 1.6, "#cfae72"], [1.6, 1.7, "#c39f63"], [5.4, 3, "#ae935f"]]) band(g, y, h, c, 9); }],
    Uranus: [7.5, "#9fe0e2", g => { disc(g, -3, 0, 4, "#c9f3f1", 6); }],
    Neptune: [7.5, "#4470e0", g => { band(g, -3.6, 1.6, "#3158c0", 8); band(g, 3.4, 2, "#5b8af0", 8); disc(g, -1.6, 1, 2.3, "#223f94", 1.4); disc(g, 2.6, -1.4, 2.4, "#e4ecff", .5, -.15); disc(g, -1.4, 3.2, 1.7, "#dbe6ff", .4); }],
    Ceres: [4.5, "#98928b", g => { disc(g, -1.4, 1.4, 1.2, "#716c66"); disc(g, 1.2, -1, .9, "#ffffff"); disc(g, 2.4, 1.6, .7, "#75706a"); }],
  };
  function drawPlanet(g, name) {
    if (!PLANETS[name]) return drawRock(g, name, name === "Vesta" ? "#c9bca8" : "#a5a9b4", 5.5);
    const [r, color, detail] = PLANETS[name];
    halo(g, r, r * 2.2, color);
    if (name === "Saturn") { g.rotate(-.35); ring(g, 16.5, 4.6, 0, "#a58f62", 1.6, Math.PI, TAU); ring(g, 13, 3.6, 0, "#dcc48e", 3, Math.PI, TAU); }
    if (name === "Uranus") ring(g, 12, 3, 1.35, "#79aeb4", 1, Math.PI, TAU);
    g.save(); g.beginPath(); g.arc(0, 0, r, 0, TAU); g.clip();
    g.fillStyle = color; g.fillRect(-r, -r, 2 * r, 2 * r); detail(g);
    const shade = g.createRadialGradient(-r * .35, -r * .35, r * .3, -r * .2, -r * .2, r * 1.35);
    shade.addColorStop(0, "rgba(6,10,22,0)"); shade.addColorStop(1, "rgba(6,10,22,0.72)");
    g.fillStyle = shade; g.fillRect(-r, -r, 2 * r, 2 * r); g.restore();
    if (name === "Saturn") { ring(g, 16.5, 4.6, 0, "#b8a06e", 1.6, 0, Math.PI); ring(g, 13, 3.6, 0, "#f0dba6", 3, 0, Math.PI); }
    if (name === "Uranus") ring(g, 12, 3, 1.35, "#b9e6e8", 1, 0, Math.PI);
  }
  function drawSun(g) {
    halo(g, 11, 34, "#ffcf8a");
    const s = g.createRadialGradient(0, 0, 0, 0, 0, 12); s.addColorStop(0, "#f3cb86"); s.addColorStop(.7, "#e8b36c"); s.addColorStop(1, "#c98543");
    disc(g, 0, 0, 12, s); disc(g, 4, -3, 1.1, "#a8682f"); disc(g, 6, -2, .7, "#a8682f"); disc(g, -4, 4, .8, "#a8682f");
    g.strokeStyle = "#e8b36c99"; g.lineWidth = 1.3; g.beginPath(); // coronal streaks
    for (let i = 0; i < 12; i++) { const a = i / 12 * TAU, q = i % 2 ? 17 : 20; g.moveTo(14.5 * Math.cos(a), 14.5 * Math.sin(a)); g.lineTo(q * Math.cos(a), q * Math.sin(a)); }
    g.stroke();
  }
  // lit: a path over the sunlit part; the dark seas stay upright whatever the phase
  function moon(g, r, lit) {
    halo(g, r, r * 2, "#dfe5ee"); disc(g, 0, 0, r, "#2a3140");
    g.save(); g.clip(lit); disc(g, 0, 0, r + 1, "#e9ebee");
    for (const [x, y, a, b] of [[-.35, -.35, .3, .26], [.12, -.35, .2, .17], [.42, -.12, .22, .18], [.72, -.25, .12, .15], [-.55, .1, .24, .34], [-.2, .42, .2, .15], [.6, .22, .14, .18]]) disc(g, x * r, y * r, a * r, "#b3b8c2", b * r);
    disc(g, -.08 * r, .72 * r, .09 * r, "#ffffff"); g.restore();
  }
  // A lumpy rock whose shape comes from its name, so each one keeps its own
  function drawRock(g, name, color, r = 6) {
    let seed = 7; for (const c of name) seed = (seed * 31 + c.charCodeAt(0)) % 9973;
    const next = () => (seed = (seed * 137 + 71) % 9973) / 9973;
    g.fillStyle = color; g.beginPath();
    for (let i = 0; i < 9; i++) { const a = i / 9 * TAU, d = r * (.78 + .32 * next()); g.lineTo(d * 1.15 * Math.cos(a), d * .85 * Math.sin(a)); }
    g.closePath(); g.fill(); g.clip();
    disc(g, r * .5, r * .7, r, "rgba(8,10,24,0.35)", r * .6);
    for (const [k, q] of [[.28, .27], [.2, .2], [.15, .14]]) disc(g, (next() - .5) * r * 1.3, (next() - .5) * r, r * k, "rgba(8,10,24,0.55)", r * q);
  }

  // Spacecraft: solar panels (dimmer), body, thin lines, dark details
  const box = (x, y, w, h) => `M${x} ${y}h${w}v${h}h${-w}z`, both = f => f(1) + f(-1);
  const circle = (x, y, r) => `M${x - r} ${y}a${r} ${r} 0 1 1 ${2 * r} 0a${r} ${r} 0 1 1 ${-2 * r} 0z`;
  const poly = (n, x, y, r, turn = 0) => "M" + Array.from({ length: n }, (_, i) => `${x + r * Math.cos(turn + i / n * TAU)} ${y + r * Math.sin(turn + i / n * TAU)}`).join("L") + "z";
  const spoke = (a, r0, r1, w) => { const c = Math.cos(a), s = Math.sin(a), p = (r, k) => `${r * c - k * s} ${r * s + k * c}`; return `M${p(r0, -w)}L${p(r1, -w)}L${p(r1, w)}L${p(r0, w)}z`; };
  const cross = s => box(s * 8.6 - 1.5, -1.5, 3, 3) + box(s * 5.2 - 1.5, -1.5, 3, 3) + box(s * 12 - 1.5, -1.5, 3, 3) + box(s * 8.6 - 1.5, -4.9, 3, 3) + box(s * 8.6 - 1.5, 1.9, 3, 3);
  const THREE = [-TAU / 4, TAU / 12, TAU * 5 / 12];
  const CRAFT = Object.fromEntries(Object.entries({
    "Voyager 1": ["", circle(0, 0, 5.5) + box(8, 4, 3.5, 3) + "M-12 7l5-3 1.4 2.3-5 3z", "M4-4L13-12M-4 3L-7 5M4 3L9 5.5M-3 5L-6 12", circle(0, 0, 1.4)],
    "New Horizons": ["", "M-8 7L8 7L4 0L-4 0z" + "M-7-5Q0 2 7-5z" + box(8, 3.5, 5, 3), "M0-4V-10M-2.6-4L0-10L2.6-4", box(9.4, 3.5, .7, 3) + box(11.2, 3.5, .7, 3) + circle(-2, 4, 1)],
    "James Webb": ["M-13 6L0 1.5L13 6L0 11.5z", [[0, 0], ...[0, 1, 2, 3, 4, 5].map(i => [3.7 * Math.cos(i * TAU / 6 + TAU / 12), 3.7 * Math.sin(i * TAU / 6 + TAU / 12)])].map(([x, y]) => poly(6, x, y - 4.5, 1.95)).join(""), "M0 1V6", ""],
    "Juno": [THREE.map(a => spoke(a, 3.6, 13, 2.1)).join(""), poly(6, 0, 0, 3.4), "", THREE.map(a => spoke(a, 6.4, 7, 2.1) + spoke(a, 9.6, 10.2, 2.1)).join("") + circle(0, 0, 1.2)],
    "Parker Solar Probe": [both(s => `M${s * 3} 1L${s * 10} 6L${s * 9} 8.5L${s * 3} 4.5z`), "M-7.5-10H7.5L6-7H-6z" + "M-2.5-5.5H2.5L3.6 5H-3.6z", both(s => `M${s * 2}-5.5L${s * 5}-7M${s * 3} 5L${s * 5} 12`), ""],
    "JUICE": [both(cross), circle(0, 0, 3.6), "M0-3V-11M0 3L4 10", circle(0, 0, 1)],
    "Europa Clipper": [both(s => box(s > 0 ? 3.8 : -13.8, -2.8, 10, 5.6)), box(-2, -7, 4, 14) + circle(0, -3, 3.4), "M0 7V12M-4 12H4", both(s => box(s * 7.2 - .3, -2.8, .6, 5.6) + box(s * 10.5 - .3, -2.8, .6, 5.6)) + circle(0, -3, .9)],
    "Solar Orbiter": [both(s => `M${s * 4.6}-1.4L${s * 13.5}-4.4L${s * 13.5} -.6L${s * 4.6} 2.4z`), box(-4.4, -4.6, 8.8, 9.2), "M0 4.6V12M-2.5 12H2.5M-4-4L-7-10M4-4L7-10", circle(-1.8, -1.6, .9) + circle(1.8, -1.6, .9) + circle(0, 1.8, .9)],
    "Lucy": [both(s => poly(10, s * 8, 0, 5.6)), box(-1.7, -4.5, 3.4, 8) + "M-3.6-7.6Q0-3 3.6-7.6z", "", both(s => [0, 1, 2, 3, 4].map(i => { const a = i / 5 * TAU / 2, c = 5.6 * Math.cos(a), d = 5.6 * Math.sin(a); return `M${s * 8 - c - .2} ${-d}L${s * 8 + c - .2} ${d}L${s * 8 + c + .2} ${d}L${s * 8 - c + .2} ${-d}z`; }).join(""))],
    "Psyche": [both(cross), box(-2.6, -5, 5.2, 9) + "M-3.6-8.6Q0-4 3.6-8.6z", "", box(-1.4, -2, 2.8, 2.8), "M-1.6 5L1.6 5L0 13z"],
    "ISS": [[-11.6, -7.4, 7.4, 11.6].map(x => box(x - 1.6, -7.5, 3.2, 6.6) + box(x - 1.6, .9, 3.2, 6.6)).join(""), box(-13, -.7, 26, 1.4) + box(-1.5, -5.5, 3, 12) + box(-4, -4.4, 8, 2.2), "", ""],
    "Tiangong": [both(s => box(s > 0 ? 9 : -12, -8, 3, 12)) + both(s => box(s > 0 ? 2 : -6, 6, 4, 2.2)), box(-1.6, -5, 3.2, 14) + box(-9, -3.6, 18, 3.2), "", ""],
    "Hubble": [both(s => box(s > 0 ? 4.2 : -8.4, -4.5, 4.2, 9)), box(-2.6, -7, 5.2, 7) + box(-3.2, 0, 6.4, 7.5), "M-2.6-7L-5.5-11.5M-4.5 0H4.5", ""],
    satellite: [both(s => box(s > 0 ? 1.3 : -4.3, -1, 3, 2)), box(-1, -1.5, 2, 3), "", ""],
    rocket: ["", "M-1 3V-2L0-3.6L1-2V3z", "", ""],
  }).map(([name, parts]) => [name, parts.map(p => new Path2D(p))]));
  CRAFT["Voyager 2"] = CRAFT["Voyager 1"];

  function drawCraft(g, name, color) {
    const [panels, body, lines, dark, flame] = CRAFT[name] ?? CRAFT.satellite;
    g.fillStyle = g.strokeStyle = color; g.lineWidth = 1;
    g.globalAlpha = .6; g.fill(panels);
    g.globalAlpha = 1; g.stroke(lines); g.fill(body);
    g.fillStyle = "#0b1122"; g.globalAlpha = .75; g.fill(dark);
    if (flame) { g.fillStyle = "#7fc4ff"; g.fill(flame); }
  }
  return {
    moon,
    sun: (g, xy) => stamp(g, "sun", xy, 34, drawSun),
    planet: (g, name, xy) => stamp(g, name, xy, 27, p => drawPlanet(p, name)),
    rock: (g, name, xy, color) => stamp(g, name, xy, 8, p => drawRock(p, name, color)),
    craft: (g, name, xy, color, turn, alpha) => stamp(g, name, xy, name === "rocket" || name === "satellite" ? 5 : 15, p => drawCraft(p, name, color), turn, alpha),
    radius: name => (PLANETS[name]?.[0] ?? 5.5) * SCALE,
  };
})();
