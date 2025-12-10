async function fetchSuppliers() {
  const baseUrl =
    process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
  const res = await fetch(`${baseUrl}/api/v1/suppliers`, { cache: "no-store" });
  if (!res.ok) {
    throw new Error("Failed to fetch suppliers");
  }
  return res.json();
}

export default async function SuppliersPage() {
  let suppliers: any[] = [];
  try {
    suppliers = await fetchSuppliers();
  } catch {
    // в реальном приложении здесь будет отображение ошибки
  }

  return (
    <main style={{ padding: "2rem", fontFamily: "system-ui, sans-serif" }}>
      <h1>Поставщики бетона</h1>
      {suppliers.length === 0 ? (
        <p>Поставщики ещё не загружены. Запустите парсинг через API.</p>
      ) : (
        <table style={{ width: "100%", marginTop: "1rem", borderCollapse: "collapse" }}>
          <thead>
            <tr>
              <th style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>ID</th>
              <th style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>Название</th>
              <th style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>Сайт</th>
              <th style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>Рейтинг</th>
              <th style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>Описание</th>
            </tr>
          </thead>
          <tbody>
            {suppliers.map((s) => (
              <tr key={s.id}>
                <td style={{ padding: "4px 8px" }}>{s.id}</td>
                <td style={{ padding: "4px 8px" }}>{s.name}</td>
                <td style={{ padding: "4px 8px" }}>
                  {s.website ? (
                    <a href={s.website} target="_blank">
                      {s.website}
                    </a>
                  ) : (
                    "—"
                  )}
                </td>
                <td style={{ padding: "4px 8px" }}>{s.rating_score?.toFixed?.(3) ?? "—"}</td>
                <td style={{ padding: "4px 8px", maxWidth: "320px" }}>
                  {s.short_info || "—"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </main>
  );
}


