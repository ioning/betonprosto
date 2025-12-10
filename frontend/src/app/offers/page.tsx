async function fetchOffers() {
  const baseUrl =
    process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
  const res = await fetch(`${baseUrl}/api/v1/offers`, {
    // Для простоты отключаем кэширование
    cache: "no-store",
  });
  if (!res.ok) {
    throw new Error("Failed to fetch offers");
  }
  return res.json();
}

export default async function OffersPage() {
  let offers: any[] = [];
  try {
    offers = await fetchOffers();
  } catch {
    // noop, в реальном приложении показать сообщение об ошибке
  }

  return (
    <main style={{ padding: "2rem", fontFamily: "system-ui, sans-serif" }}>
      <h1>Каталог предложений по бетону</h1>
      {offers.length === 0 ? (
        <p>Пока нет данных о предложениях. Добавьте записи через API или админку.</p>
      ) : (
        <table style={{ width: "100%", marginTop: "1rem", borderCollapse: "collapse" }}>
          <thead>
            <tr>
              <th style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>ID</th>
              <th style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>Марка</th>
              <th style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>Цена, ₽/м³</th>
              <th style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>Поставщик ID</th>
            </tr>
          </thead>
          <tbody>
            {offers.map((offer) => (
              <tr key={offer.id}>
                <td style={{ padding: "4px 8px" }}>{offer.id}</td>
                <td style={{ padding: "4px 8px" }}>{offer.concrete_brand}</td>
                <td style={{ padding: "4px 8px" }}>{offer.price_per_m3}</td>
                <td style={{ padding: "4px 8px" }}>{offer.supplier_id}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </main>
  );
}




