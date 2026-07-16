const colors = ["#b8f34a", "#61d8c7", "#ff9f5a"];
const canvas = document.querySelector("#eeg-chart");
const context = canvas.getContext("2d");
const trialSelect = document.querySelector("#trial-select");
const reloadButton = document.querySelector("#reload-button");
const requestStatus = document.querySelector("#request-status");

let currentPayload = null;

function prepareTrialOptions(trialCount) {
  if (trialSelect.options.length === trialCount) return;
  trialSelect.replaceChildren();
  for (let index = 0; index < trialCount; index += 1) {
    const option = document.createElement("option");
    option.value = String(index);
    option.textContent = `Trial ${String(index + 1).padStart(2, "0")}`;
    trialSelect.append(option);
  }
}

function renderLegend(channels) {
  const legend = document.querySelector("#legend");
  legend.replaceChildren();
  channels.forEach((channel, index) => {
    const item = document.createElement("span");
    item.className = "legend-item";
    item.innerHTML = `<span class="legend-swatch" style="background:${colors[index]}"></span>${channel}`;
    legend.append(item);
  });
}

function renderMetrics(payload) {
  const metrics = document.querySelector("#metrics");
  metrics.replaceChildren();
  payload.statistics.forEach((statistic) => {
    const card = document.createElement("article");
    card.className = "metric";
    card.innerHTML = `
      <span>${statistic.channel} · mean / std</span>
      <strong>${statistic.mean.toFixed(3)} / ${statistic.std.toFixed(3)}</strong>
    `;
    metrics.append(card);
  });
}

function resizeCanvas() {
  const ratio = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  canvas.width = Math.max(1, Math.floor(rect.width * ratio));
  canvas.height = Math.max(1, Math.floor(rect.height * ratio));
  context.setTransform(ratio, 0, 0, ratio, 0, 0);
}

function drawChart(payload) {
  resizeCanvas();
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  const margin = { top: 22, right: 20, bottom: 38, left: 48 };
  const plotWidth = width - margin.left - margin.right;
  const plotHeight = height - margin.top - margin.bottom;
  const laneHeight = plotHeight / payload.signals.length;

  context.clearRect(0, 0, width, height);
  context.font = "12px system-ui";
  context.lineWidth = 1;

  for (let tick = 0; tick <= payload.duration_seconds; tick += 1) {
    const x = margin.left + (tick / payload.duration_seconds) * plotWidth;
    context.strokeStyle = "#26312b";
    context.beginPath();
    context.moveTo(x, margin.top);
    context.lineTo(x, margin.top + plotHeight);
    context.stroke();
    context.fillStyle = "#8d9b93";
    context.fillText(`${tick}s`, x - 5, height - 12);
  }

  payload.signals.forEach((signal, channelIndex) => {
    const centerY = margin.top + laneHeight * (channelIndex + 0.5);
    context.strokeStyle = "#26312b";
    context.beginPath();
    context.moveTo(margin.left, centerY);
    context.lineTo(width - margin.right, centerY);
    context.stroke();

    context.fillStyle = "#8d9b93";
    context.fillText(payload.channels[channelIndex], 8, centerY + 4);

    context.strokeStyle = colors[channelIndex];
    context.lineWidth = 1.1;
    context.beginPath();
    signal.forEach((value, sampleIndex) => {
      const x = margin.left + (sampleIndex / (signal.length - 1)) * plotWidth;
      const y = centerY - value * laneHeight * 0.24;
      if (sampleIndex === 0) context.moveTo(x, y);
      else context.lineTo(x, y);
    });
    context.stroke();
  });
}

async function loadTrial() {
  requestStatus.textContent = "正在读取模拟 EEG…";
  reloadButton.disabled = true;
  try {
    const response = await fetch(`/api/eeg/simulated?trial=${trialSelect.value || 0}`);
    if (!response.ok) throw new Error(`请求失败：${response.status}`);
    currentPayload = await response.json();
    prepareTrialOptions(currentPayload.shape[0]);
    trialSelect.value = String(currentPayload.trial_index);
    document.querySelector("#shape-value").textContent = currentPayload.shape.join(" × ");
    renderLegend(currentPayload.channels);
    renderMetrics(currentPayload);
    drawChart(currentPayload);
    requestStatus.textContent = `${currentPayload.sampling_rate} Hz · ${currentPayload.duration_seconds} 秒 · Trial ${currentPayload.trial_index + 1}`;
  } catch (error) {
    requestStatus.textContent = error.message;
  } finally {
    reloadButton.disabled = false;
  }
}

trialSelect.addEventListener("change", loadTrial);
reloadButton.addEventListener("click", loadTrial);
window.addEventListener("resize", () => {
  if (currentPayload) drawChart(currentPayload);
});

loadTrial();

