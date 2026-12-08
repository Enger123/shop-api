
const API = "http://localhost:8000";

async function loadProducts() {
  const response = await fetch(`${API}/products`);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const products = await response.json();

  const list = document.getElementById("products");
  list.innerHTML = "";
  for (const p of products) {
    const li = document.createElement("li");
    li.textContent = `${p.name} — ${p.price} (в наявності: ${p.stock})`;
    list.append(li);
  }
}

loadProducts().catch(err => console.error(err));