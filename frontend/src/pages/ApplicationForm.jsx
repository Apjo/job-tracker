import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api.js";

export default function ApplicationForm() {
  const navigate = useNavigate();
  const [companies, setCompanies] = useState([]);
  const [companyId, setCompanyId] = useState("");
  const [role, setRole] = useState("");
  const [appliedDate, setAppliedDate] = useState(
    new Date().toISOString().slice(0, 10)
  );
  const [notes, setNotes] = useState("");

  useEffect(() => {
    api.getCompanies().then((cs) => {
      setCompanies(cs);
      if (cs.length) setCompanyId(String(cs[0].id));
    });
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    await api.createApplication({
      company_id: Number(companyId),
      role,
      applied_date: appliedDate,
      notes,
    });
    navigate("/applications");
  };

  return (
    <div>
      <h2>New Application</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-row">
          <label>Company</label>
          <select value={companyId} onChange={(e) => setCompanyId(e.target.value)}>
            {companies.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </div>
        <div className="form-row">
          <label>Role</label>
          <input value={role} onChange={(e) => setRole(e.target.value)} required />
        </div>
        <div className="form-row">
          <label>Applied date</label>
          <input
            type="date"
            value={appliedDate}
            onChange={(e) => setAppliedDate(e.target.value)}
          />
        </div>
        <div className="form-row">
          <label>Notes</label>
          <textarea value={notes} onChange={(e) => setNotes(e.target.value)} />
        </div>
        <button type="submit">Save</button>
      </form>
    </div>
  );
}
