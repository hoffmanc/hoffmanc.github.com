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

  let counter = 0;
  const val = await get(counter_key);
  if(val.status == "SUCCESS" && val.val != "NaN") {
    counter = Number.parseInt(val.val, 10);
  }
  counter += 1;

  // execute most of the the logic locally for visibility
  if (window.location.hostname == "localhost"){
    return;
  }

  await set(counter_key, String(counter));
}

main()
