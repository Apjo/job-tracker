import { Link } from "react-router-dom";
import StatusBadge from "./StatusBadge.jsx";

export default function ApplicationCard({ application }) {
  return (
    <div className={`card${application.archived ? " archived" : ""}`}>
      <Link to={`/applications/${application.id}`}>
        <strong>{application.company.name}</strong> — {application.role}
      </Link>
      <div>
        <StatusBadge status={application.status} /> applied {application.applied_date}
        {" · "}updated {application.last_update_date}
      </div>
    </div>
  );
}
