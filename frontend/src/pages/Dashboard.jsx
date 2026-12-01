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

      <h3>Most recent activity</h3>
      {stats.most_recent_activity ? (
        <div className="card">
          <Link to={`/applications/${stats.most_recent_activity.id}`}>
            {stats.most_recent_activity.company.name} — {stats.most_recent_activity.role}
          </Link>
          <div>updated {stats.most_recent_activity.last_update_date}</div>
        </div>
      ) : (
        <p>No applications yet.</p>
      )}
    </div>
  );
}
