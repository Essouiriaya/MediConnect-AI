import { Link, useNavigate } from "react-router-dom";
import { HeartPulse, LogOut } from "lucide-react";
import { useAuth } from "../../contexts/AuthContext.jsx";

const DASHBOARD_ROUTES = {
  PATIENT: "/dashboard/patient",
  DOCTOR: "/dashboard/doctor",
  SECRETARY: "/dashboard/secretary",
  ADMIN: "/dashboard/admin",
};

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <header className="bg-white border-b border-slate-100 sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 font-bold text-lg text-primary">
          <HeartPulse className="h-7 w-7 text-secondary" />
          MediConnect AI
        </Link>
        <nav className="flex items-center gap-4">
          <Link to="/doctors" className="text-sm font-medium text-slate-600 hover:text-primary">
            Trouver un médecin
          </Link>
          <Link to="/chatbot" className="text-sm font-medium text-slate-600 hover:text-primary">
            MediBot
          </Link>
          {user ? (
            <>
              <Link
                to={DASHBOARD_ROUTES[user.role] || "/"}
                className="text-sm font-medium text-slate-600 hover:text-primary"
              >
                Tableau de bord
              </Link>
              <button
                onClick={handleLogout}
                className="flex items-center gap-1 text-sm text-slate-500 hover:text-rose-600"
                title="Se déconnecter"
              >
                <LogOut className="h-4 w-4" />
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="text-sm font-medium text-slate-600 hover:text-primary">
                Connexion
              </Link>
              <Link to="/register" className="btn-primary text-sm">S'inscrire</Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}