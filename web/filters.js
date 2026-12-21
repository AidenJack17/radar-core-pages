export function filterRecords(records, { category, query, status, sort }) {
  const term = query.trim().toLowerCase();
  const result = records.filter(row => {
    if (category && row.category !== category) return false;
    if (status === "new" && !row.is_new) return false;
    if (status === "done" && !row.analyzed) return false;
    if (status === "pending" && row.analyzed) return false;
    return !term || [row.title, row.source, row.department ?? "", row.content].some(
      value => value.toLowerCase().includes(term)
    );
  });
  return sort === "oldest" ? result.reverse() : result;
}
