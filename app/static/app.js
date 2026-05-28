const state = {
  uploadId: null,
  imageWidth: 0,
  imageHeight: 0,
  mode: "point",
  polygon: [],
};

const uploadForm = document.getElementById("upload-form");
const fileInput = document.getElementById("file-input");
const statusEl = document.getElementById("status");
const metadataList = document.getElementById("metadata-list");
const image = document.getElementById("thermal-image");
const overlay = document.getElementById("overlay");
const pointReadout = document.getElementById("point-readout");
const polygonReadout = document.getElementById("polygon-readout");
const summaryReadout = document.getElementById("summary-readout");
const modePoint = document.getElementById("mode-point");
const modePolygon = document.getElementById("mode-polygon");
const finishPolygon = document.getElementById("finish-polygon");
const clearOverlay = document.getElementById("clear-overlay");

function setMode(mode) {
  state.mode = mode;
  modePoint.classList.toggle("active", mode === "point");
  modePolygon.classList.toggle("active", mode === "polygon");
}

function svgPoint(evt) {
  const rect = overlay.getBoundingClientRect();
  return {
    x: ((evt.clientX - rect.left) / rect.width) * state.imageWidth,
    y: ((evt.clientY - rect.top) / rect.height) * state.imageHeight,
  };
}

function renderPolygon() {
  overlay.innerHTML = "";
  if (state.polygon.length === 0) {
    return;
  }

  const points = state.polygon.map((p) => `${p.x},${p.y}`).join(" ");
  const polyline = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
  polyline.setAttribute("points", points);
  polyline.setAttribute("fill", "rgba(231,111,81,0.18)");
  polyline.setAttribute("stroke", "#e76f51");
  polyline.setAttribute("stroke-width", "3");
  overlay.appendChild(polyline);

  state.polygon.forEach((point) => {
    const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    circle.setAttribute("cx", point.x);
    circle.setAttribute("cy", point.y);
    circle.setAttribute("r", "5");
    circle.setAttribute("fill", "#2a9d8f");
    overlay.appendChild(circle);
  });
}

async function uploadFile(event) {
  event.preventDefault();
  if (!fileInput.files.length) {
    statusEl.textContent = "Choose a JPEG first.";
    return;
  }

  const form = new FormData();
  form.append("file", fileInput.files[0]);
  statusEl.textContent = "Analyzing image...";
  const response = await fetch("/api/uploads", { method: "POST", body: form });
  const data = await response.json();
  if (!response.ok) {
    statusEl.textContent = data.detail || "Upload failed.";
    return;
  }

  state.uploadId = data.upload_id;
  state.imageWidth = data.display_width;
  state.imageHeight = data.display_height;
  state.polygon = [];

  image.src = data.image_url;
  image.hidden = false;
  overlay.hidden = false;
  overlay.setAttribute("viewBox", `0 0 ${state.imageWidth} ${state.imageHeight}`);

  statusEl.textContent = `Loaded ${data.filename}`;
  summaryReadout.textContent = `Thermal raster: ${data.thermal_width}x${data.thermal_height}. Min ${data.temperature_summary.min.toFixed(2)} C, max ${data.temperature_summary.max.toFixed(2)} C, mean ${data.temperature_summary.mean.toFixed(2)} C.`;

  metadataList.innerHTML = "";
  Object.entries(data.metadata.summary).forEach(([key, value]) => {
    if (!value) return;
    const dt = document.createElement("dt");
    dt.textContent = key.replaceAll("_", " ");
    const dd = document.createElement("dd");
    dd.textContent = value;
    metadataList.append(dt, dd);
  });

  renderPolygon();
}

async function handlePointLookup(point) {
  const response = await fetch(`/api/uploads/${state.uploadId}/point`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(point),
  });
  const data = await response.json();
  if (!response.ok) {
    pointReadout.textContent = data.detail || "Point lookup failed.";
    return;
  }
  pointReadout.textContent = `Point ${data.display_point.x.toFixed(1)}, ${data.display_point.y.toFixed(1)} -> ${data.temperature.toFixed(2)} C (thermal ${data.thermal_point.x}, ${data.thermal_point.y})`;
}

async function finishPolygonMeasurement() {
  if (!state.uploadId || state.polygon.length < 3) {
    polygonReadout.textContent = "Polygon needs at least 3 points.";
    return;
  }
  const response = await fetch(`/api/uploads/${state.uploadId}/polygon`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ points: state.polygon }),
  });
  const data = await response.json();
  if (!response.ok) {
    polygonReadout.textContent = data.detail || "Polygon analysis failed.";
    return;
  }
  polygonReadout.textContent = `Pixels ${data.count}. Min ${data.min.toFixed(2)} C at (${data.min_point.x}, ${data.min_point.y}), max ${data.max.toFixed(2)} C at (${data.max_point.x}, ${data.max_point.y}), mean ${data.mean.toFixed(2)} C.`;
}

overlay.addEventListener("click", async (event) => {
  if (!state.uploadId) return;
  const point = svgPoint(event);
  if (state.mode === "point") {
    await handlePointLookup(point);
    return;
  }
  state.polygon.push(point);
  renderPolygon();
});

modePoint.addEventListener("click", () => setMode("point"));
modePolygon.addEventListener("click", () => setMode("polygon"));
finishPolygon.addEventListener("click", finishPolygonMeasurement);
clearOverlay.addEventListener("click", () => {
  state.polygon = [];
  renderPolygon();
  polygonReadout.textContent = "Draw a polygon to measure min, max, and mean.";
});
uploadForm.addEventListener("submit", uploadFile);

