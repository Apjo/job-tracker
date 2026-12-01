const STATUSES = ["APPLIED", "PHONE_SCREEN", "ONSITE", "OFFER", "REJECTED", "GHOSTED"];

export default function FilterBar({ status, onStatusChange, direction, onDirectionChange }) {
  return (
    <div className="form-row" style={{ flexDirection: "row", gap: 12 }}>
      <select value={status} onChange={(e) => onStatusChange(e.target.value)}>
        <option value="">All statuses</option>
        {STATUSES.map((s) => (
          <option key={s} value={s}>
            {s}
          </option>
        ))}
      </select>
      <select value={direction} onChange={(e) => onDirectionChange(e.target.value)}>
        <option value="desc">Newest first</option>
        <option value="asc">Oldest first</option>
      </select>
    </div>
  );
}
