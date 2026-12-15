const ns = "http://www.w3.org/2000/svg";

function svgNode(name, attrs) {
  const node = document.createElementNS(ns, name);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  return node;
}

export function sparkline(id, values, label) {
  const svg = svgNode("svg", { viewBox: "0 0 158 62", class: "spark", role: "img", "aria-label": label });
  const title = svgNode("title", {});
  title.textContent = label + " · " + values.join(", ");
  const gradient = svgNode("linearGradient", { id, x2: 0, y2: 1 });
  for (const [offset, opacity] of [[0, 0.28], [1, 0]]) {
    gradient.append(svgNode("stop", {offset, "stop-color": "currentColor", "stop-opacity": opacity}));
  }
  const max = Math.max(...values, 1);
  const ys = values.map(n => 54 - n * 46 / max);
  const dx = 148 / (values.length - 1);
  let line = "M4 " + ys[0];
  for (let i = 1; i < ys.length; i++) {
    const x = 4 + dx * i;
    line += ` C${x - dx * .6} ${ys[i-1]},${x - dx * .4} ${ys[i]},${x} ${ys[i]}`;
  }
  svg.append(title, gradient,
    svgNode("path", {d: line + " V62 H4Z", fill: "url(#" + id + ")"}),
    svgNode("path", {d: line, stroke: "currentColor", "stroke-width": 2.6, fill: "none"}),
    svgNode("circle", {cx: 152, cy: ys.at(-1), r: 4, fill: "currentColor", stroke: "white", "stroke-width": 1.5}));
  return svg;
}

export function donut(svg, categories, counts, total) {
  svg.replaceChildren();
  let offset = 0;
  const circle = { cx: 100, cy: 100, r: 86, "stroke-width": 25, fill: "none", pathLength: 100 };
  if (!total) svg.append(svgNode("circle", {...circle, stroke: "#e9eef5"}));
  for (const c of categories) {
    if (!counts[c.id]) continue;
    const size = counts[c.id] * 100 / total;
    const gap = size === 100 ? 0 : Math.min(.52, size / 4);
    svg.append(svgNode("circle", {...circle, stroke: c.color,
      "stroke-dasharray": (size - gap) + " " + (100 - size + gap),
      "stroke-dashoffset": -offset, transform: "rotate(-90 100 100)"}));
    offset += size;
  }
}
