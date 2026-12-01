const form = document.querySelector('#calculator');
const result = document.querySelector('#result');
const button = form.querySelector('button');
const usd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const body = Object.fromEntries([...new FormData(form)].map(([key, value]) => [key, Number(value)]));
  body.current_cache_hit_rate /= 100;
  button.disabled = true;
  result.textContent = 'Calculating…';
  try {
    const response = await fetch('/api/try-route', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body), signal: AbortSignal.timeout(12000)
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    result.textContent = `${usd.format(data.baseline_usd)} today → ${usd.format(data.cache_scenario_usd)} at ${Math.round(data.scenario_cache_hit_rate * 100)}% cache hits. Estimated difference: ${usd.format(data.estimated_savings_usd)} per month.`;
  } catch {
    result.textContent = 'Could not calculate an estimate. Check your inputs and try again.';
  } finally {
    button.disabled = false;
  }
});
