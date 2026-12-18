const API_BASE = "https://api.keyval.org";

async function set(key, value) {
  const response = await fetch(`${API_BASE}/set`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ key, val: value })
  });
  return response.json();
}

async function get(key) {
  const response = await fetch(`${API_BASE}/get`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ key })
  });
  return response.json();
}

async function main() {
  const counter_key = "53309da9-2340-40e3-bf5e-032835bd60f3";

  let counter = { total: 0, [window.location.pathname]: 0 };
  const val = await get(counter_key);
  if(val.status == "SUCCESS" && val.val != "NaN") {
    if(val.val.match(/^\d+$/)) {
      counter.total = Number.parseInt(val.val, 10);
    } else {
      counter = JSON.parse(val.val);
    }
  }
  counter.total += 1;
  counter[window.location.pathname] += 1;

  const counter_div = document.querySelector("#counter")
  counter_div.textContent = `Visits: ${counter.total}`;

  // execute most of the the logic locally for visibility
  if (window.location.hostname == "localhost"){
    console.log(counter);
    return;
  }

  await set(counter_key, JSON.stringify(counter));
}

main()
