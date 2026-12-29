const box = document.getElementById("q");
box.addEventListener("change", async () => {
  const response = await fetch("/products?q=" + encodeURIComponent(box.value));
  const products = response.ok ? await response.json() : [];
  document.getElementById("heading").textContent = "Results for " + box.value;
  document.getElementById("results").replaceChildren(
    ...products.map((product) => {
      const item = document.createElement("li");
      item.textContent = product.name;
      return item;
    })
  );
});
