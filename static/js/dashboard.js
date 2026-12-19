(function () {
  if (typeof Chart === "undefined") return;
  const data = JSON.parse(document.getElementById("chart-data").textContent);
  const make = (id, type, labels, values, label) => new Chart(document.getElementById(id), {
    type,
    data: { labels, datasets: [{ label, data: values,
      backgroundColor: type === "doughnut" ? ["#8b5e3c", "#e0a458"] : "#8b5e3c" }] },
    options: { plugins: { legend: { display: type === "doughnut" } } },
  });
  make("revenueChart", "bar", data.days, data.revenue, "Revenue");
  make("methodChart", "doughnut", data.methods, data.amounts, "Amount");
  make("productChart", "bar", data.products, data.quantities, "Quantity sold");
})();
