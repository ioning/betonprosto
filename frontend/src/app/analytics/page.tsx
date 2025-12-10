async function fetchMarketAnalytics() {
  const baseUrl =
    process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
  const res = await fetch(`${baseUrl}/api/v1/analytics/market`, {
    cache: "no-store",
  });
  if (!res.ok) {
    throw new Error("Failed to fetch analytics");
  }
  return res.json();
}

export default async function AnalyticsPage() {
  let data: any = null;
  try {
    data = await fetchMarketAnalytics();
  } catch {
    // заглушка
  }

  return (
    <main style={{ padding: "2rem", fontFamily: "system-ui, sans-serif" }}>
      <h1>Аналитика рынка бетона</h1>
      {!data ? (
        <p>Данных для аналитики пока нет.</p>
      ) : (
        <ul>
          <li>Число предложений: {data.offers_count}</li>
          <li>Число поставщиков: {data.suppliers_count}</li>
          <li>Минимальная цена: {data.min_price ?? "—"}</li>
          <li>Максимальная цена: {data.max_price ?? "—"}</li>
          <li>Средняя цена: {data.avg_price ?? "—"}</li>
        </ul>
      )}
    </main>
  );
}




