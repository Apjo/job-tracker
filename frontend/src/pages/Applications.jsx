import { useEffect, useState } from "react";
import { api } from "../api.js";
import ApplicationCard from "../components/ApplicationCard.jsx";
import FilterBar from "../components/FilterBar.jsx";

export default function Applications() {
  const [applications, setApplications] = useState([]);
  const [status, setStatus] = useState("");
  const [direction, setDirection] = useState("desc");
  const [includeArchived, setIncludeArchived] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    const params = { sort_by: "applied_date", direction };
    if (status) params.status = status;
    if (includeArchived) params.include_archived = true;
    api.getApplications(params).then(setApplications).catch((e) => setError(e.message));
  }, [status, direction, includeArchived]);

  return (
    <div>
      <h2>Applications</h2>
      <FilterBar
        status={status}
        onStatusChange={setStatus}
        direction={direction}
        onDirectionChange={setDirection}
        includeArchived={includeArchived}
        onIncludeArchivedChange={setIncludeArchived}
      />
      {error && <p>Error: {error}</p>}
      {applications.map((a) => (
        <ApplicationCard key={a.id} application={a} />
      ))}
    </div>
  );
}
