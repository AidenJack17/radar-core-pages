const paths = {
  panel: "M5 3h14q2 0 2 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 2-2ZM9 3v18",
  grid: "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
  landmark: "m2 8 10-5 10 5H2Zm3 3v7m5-7v7m4-7v7m5-7v7M2 21h20",
  trend: "M2 18 9 11l4 4 9-10m-7 0h7v7",
  factory: "M3 21V4h4l1 10 6-5v5l7-5v12H3Zm4-4h1m4 0h1m4 0h1",
  cpu: "M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3",
  city: "M2 21h20M4 21V7h6V3h9v18M10 7v14m4-14h1m-1 4h1m-1 4h1M7 11v1m0 3v1",
  leaf: "M20 3C16 6 6 2 4 12a7 7 0 0 0 10 8c8-3 7-11 6-17ZM3 22l12-12",
  heart: "M12 21 4 13C-3 5 7 0 12 7c5-7 15-2 8 6ZM3 12h5l2-3 3 6 2-3h6",
  book: "M12 6Q8 3 2 4v15q6-1 10 2 4-3 10-2V4q-6-1-10 2v15",
  globe: "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM2 12h20M12 2c-6 5-6 15 0 20 6-5 6-15 0-20Z",
  settings: "M10 2h4l.6 2.5 2.1.9 2.3-1.2 2 3.5-1.9 1.9v4.8l1.9 1.9-2 3.5-2.3-1.2-2.1.9L14 22h-4l-.6-2.5-2.1-.9L5 19.8l-2-3.5 1.9-1.9V9.6L3 7.7l2-3.5 2.3 1.2 2.1-.9ZM15.5 12a3.5 3.5 0 1 1-7 0 3.5 3.5 0 1 1 7 0",
  down: "m6 9 6 6 6-6", right: "m9 6 6 6-6 6", left: "m15 6-6 6 6 6",
  x: "M6 6l12 12M6 18 18 6", check: "m5 12 4 4L19 6",
  flask: "M9 3h6m-5 0v7L4 20q0 1 1 1h14q1 0 1-1l-6-10V3M8 14h8",
  refresh: "M20 10a8 8 0 1 0-1 7m1-13v6h-6",
  calendar: "M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2ZM7 3v4m10-4v4M3 10h18",
  stack: "m2 7 10-5 10 5-10 5L2 7Zm0 5 10 5 10-5M2 17l10 5 10-5",
  bolt: "M14 2 4 14h7l-1 8 10-12h-7Z",
  done: "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM7.5 12l3 3 6-6",
  sort: "M7 4v16m-4-4 4 4 4-4m6 4V4m-4 4 4-4 4 4",
  search: "M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0ZM16 16l5 5",
  filter: "M3 7h4m4 0h10M3 17h10m4 0h4M11 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0ZM17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0Z",
  pie: "M21 14a9 9 0 1 1-11-11v11ZM14 2v8h8a9 9 0 0 0-8-8Z"
};

export function icon(key) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("aria-hidden", "true");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.classList.add("icon");
  const path = document.createElementNS(svg.namespaceURI, "path");
  path.setAttribute("d", Object.hasOwn(paths, key) ? paths[key] : paths.grid);
  svg.append(path);
  return svg;
}
