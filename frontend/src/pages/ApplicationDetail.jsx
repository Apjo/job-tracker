import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { api } from "../api.js";
import StatusBadge from "../components/StatusBadge.jsx";

const STATUSES = ["APPLIED", "PHONE_SCREEN", "ONSITE", "OFFER", "REJECTED", "GHOSTED"];

export default function ApplicationDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [application, setApplication] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.getApplication(id).then(setApplication).catch((e) => setError(e.message));
  }, [id]);

  const handleStatusChange = async (status) => {
    const updated = await api.updateApplication(id, { status });
    setApplication(updated);
  };

  const handleArchiveToggle = async () => {
    const updated = await api.updateApplication(id, {
      archived: !application.archived,
    });
    setApplication(updated);
  };

  const handleDelete = async () => {
    await api.deleteApplication(id);
    navigate("/applications");
  };

  if (error) return <p>Error: {error}</p>;
  if (!application) return <p>Loading…</p>;

  return (
    <div>
      <h2>
        {application.company.name} — {application.role}
      </h2>
      <StatusBadge status={application.status} />
      <div className="form-row">
        <label>Change status</label>
        <select value={application.status} onChange={(e) => handleStatusChange(e.target.value)}>
          {STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>
      <p>Applied: {application.applied_date}</p>
      <p>Last updated: {application.last_update_date}</p>
      <p>Notes: {application.notes || "—"}</p>
      <button onClick={handleArchiveToggle}>
        {application.archived ? "Unarchive" : "Archive"}
      </button>
      <button onClick={handleDelete}>Delete</button>
    </div>
  );
}
