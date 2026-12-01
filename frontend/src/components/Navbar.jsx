import { Link } from "react-router-dom";

export default function Navbar() {
  return (
    <nav className="navbar">
      <Link to="/">Dashboard</Link>
      <Link to="/applications">Applications</Link>
      <Link to="/applications/new">+ New</Link>
    </nav>
  );
}
