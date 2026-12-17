const form = document.querySelector('#request-form');
const model = document.querySelector('#model');
const message = document.querySelector('#request');
const live = document.querySelector('#live');
const modeLabel = document.querySelector('#mode-label');
const button = document.querySelector('#predict');
const buttonLabel = document.querySelector('#predict-label');
const statusText = document.querySelector('#request-status');
const emptyState = document.querySelector('#empty-state');
const emptyMessage = document.querySelector('#empty-message');
const result = document.querySelector('#result');
const resultPanel = document.querySelector('#result-panel');
const performanceCard = document.querySelector('#model-performance');
const examples = [...document.querySelectorAll('.example')];
const labels = {
  card_arrival: 'Card arrival', card_delivery_estimate: 'Card delivery estimate',
  activate_my_card: 'Activate my card', card_not_working: 'Card not working',
  lost_or_stolen_card: 'Lost or stolen card', change_pin: 'Change PIN',
  pin_blocked: 'PIN blocked', cancel_transfer: 'Cancel transfer', pending_transfer: 'Pending transfer',
  failed_transfer: 'Failed transfer', transfer_not_received_by_recipient: 'Transfer not received by recipient',
  transfer_fee_charged: 'Transfer fee charged',
};
const percent = new Intl.NumberFormat('en', { style: 'percent', maximumFractionDigits: 1 });
const accuracyPercent = new Intl.NumberFormat('en', {
  style: 'percent', minimumFractionDigits: 2, maximumFractionDigits: 2, roundingMode: 'halfEven',
});
const modelRegistry = new Map();
let activeRequest;
let timer;
let revision = 0;

function showEmpty(hint) {
  result.hidden = true;
  emptyState.hidden = false;
  emptyMessage.textContent = hint;
}

function clearPending() {
  clearTimeout(timer);
  activeRequest?.abort();
  activeRequest = undefined;
  revision += 1;
}

function updateButton() {
  button.disabled = message.disabled || message.value.trim().length === 0 || Boolean(activeRequest);
  buttonLabel.textContent = activeRequest ? 'Predicting…' : 'Predict intent';
  resultPanel.setAttribute('aria-busy', String(Boolean(activeRequest)));
  document.querySelector('#length').textContent = `${message.value.length} / ${message.maxLength}`;
}

function resizeMessage() {
  message.style.height = 'auto';
  const borderHeight = message.offsetHeight - message.clientHeight;
  message.style.height = `${message.scrollHeight + borderHeight}px`;
}

function renderPrediction(prediction) {
  document.querySelector('#intent').textContent = labels[prediction.label] ?? prediction.label;
  document.querySelector('#confidence-text').textContent = percent.format(prediction.confidence);
  document.querySelector('#confidence-meter').value = prediction.confidence;
  const selected = modelRegistry.get(prediction.model);
  const metrics = selected?.performance;
  performanceCard.hidden = !metrics;
  if (metrics) {
    document.querySelector('#performance-title').textContent = `${selected.name} performance`;
    document.querySelector('#validation-accuracy').textContent = accuracyPercent.format(metrics.validation_accuracy);
    document.querySelector('#validation-f1').textContent = metrics.validation_macro_f1.toFixed(4);
    document.querySelector('#median-cpu-time').textContent = `${metrics.median_cpu_ms.toFixed(2)} ms`;
    document.querySelector('#model-size').textContent = `${metrics.model_size_mb.toFixed(2)} MB`;
  }
  emptyState.hidden = true;
  result.hidden = false;
}

async function predict() {
  if (button.disabled) return;
  clearPending();
  const currentRevision = revision;
  const controller = new AbortController();
  activeRequest = controller;
  updateButton();
  showEmpty('Analyzing the request…');
  statusText.textContent = '';
  message.removeAttribute('aria-invalid');
  try {
    const response = await fetch('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: message.value.trim(), model: model.value }),
      signal: controller.signal,
    });
    if (!response.ok && response.status !== 422) {
      throw new Error('The request could not be classified. Try again.');
    }
    const prediction = await response.json();
    if (currentRevision !== revision) return;
    if (response.status === 422) {
      const inputError = prediction.detail.find(({ type }) => type === 'banking_request_required');
      message.setAttribute('aria-invalid', 'true');
      statusText.textContent = inputError?.msg ?? 'Enter an English banking request between 1 and 600 characters.';
      showEmpty('Update your message to see a prediction.');
      return;
    }
    renderPrediction(prediction);
  } catch (error) {
    if (error.name === 'AbortError' || revision !== currentRevision) return;
    statusText.textContent = 'Prediction unavailable. Check the local server and try again.';
    showEmpty('Select Predict intent to try again.');
  } finally {
    if (controller === activeRequest) {
      activeRequest = undefined;
      updateButton();
    }
  }
}

function schedulePrediction() {
  clearPending();
  updateButton();
  modeLabel.textContent = live.checked ? 'Live mode' : 'Manual mode';
  statusText.textContent = '';
  message.removeAttribute('aria-invalid');
  if (button.disabled) {
    showEmpty('Enter a message and select Predict intent.');
  } else if (live.checked) {
    showEmpty('Waiting for a pause in typing…');
    timer = setTimeout(predict, 350);
  } else {
    showEmpty('Your message is ready. Select Predict intent.');
  }
}

function handleMessageInput() {
  resizeMessage();
  schedulePrediction();
}

form.addEventListener('submit', (event) => {
  event.preventDefault();
  predict();
});
message.addEventListener('input', handleMessageInput);
model.addEventListener('change', schedulePrediction);
live.addEventListener('change', schedulePrediction);
window.addEventListener('resize', resizeMessage);
examples.forEach((example) => example.addEventListener('click', () => {
  message.value = example.dataset.text;
  handleMessageInput();
  message.focus();
}));

async function loadModels() {
  try {
    const response = await fetch('/models');
    if (!response.ok) throw new Error('Model list unavailable');
    const registry = await response.json();
    for (const spec of registry.models) modelRegistry.set(spec.id, spec);
    const options = registry.models.map(({ id, name }) => new Option(name, id));
    model.replaceChildren(...options);
    model.value = registry.default;
    model.disabled = false;
    message.disabled = false;
    live.disabled = false;
    examples.forEach((example) => { example.disabled = false; });
    resizeMessage();
    updateButton();
  } catch {
    statusText.textContent = 'The local server is unavailable. Restart it and reload this page.';
    model.replaceChildren(new Option('Models unavailable'));
  }
}

loadModels();
