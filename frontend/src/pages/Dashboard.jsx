import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";
import StatusBadge from "../components/StatusBadge.jsx";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.getStats().then(setStats).catch((e) => setError(e.message));
  }, []);

  if (error) return <p>Error: {error}</p>;
  if (!stats) return <p>Loading…</p>;

  return (
    <div>
      <h2>Dashboard</h2>
      <div className="grid-3">
        <div className="card">
          <div>Total applications</div>
          <h3>{stats.total}</h3>
        </div>
        {Object.entries(stats.by_status).map(([status, count]) => (
          <div className="card" key={status}>
            <StatusBadge status={status} />
            <h3>{count}</h3>
          </div>
        ))}
      </div>

      <h3>Activity from the last 30 days</h3>
      {stats.recent_activity?.length ? (
        stats.recent_activity.map((activity) => (
          <div className="card" key={activity.id}>
            <Link to={`/applications/${activity.application.id}`}>
              {activity.application.company.name} — {activity.application.role}
            </Link>
            <div>
              {activity.activity_type === "CREATED" && "Created"}
              {activity.activity_type === "UPDATED" && "Updated"}
              {activity.activity_type === "ARCHIVED" && "Archived"}
              {activity.activity_type === "UNARCHIVED" && "Unarchived"}
              {` · ${activity.activity_date}`}
            </div>
          </div>
        ))
      ) : (
        <p>No activity in the last 30 days.</p>
      )}
    </div>
  );
}
