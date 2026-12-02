import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { CalendarDays, Bot, Search, Bell } from "lucide-react";
import api from "../services/api.js";
import { useAuth } from "../contexts/AuthContext.jsx";
import Spinner from "../components/common/Spinner.jsx";
import EmptyState from "../components/common/EmptyState.jsx";
import AppointmentCard from "../components/appointments/AppointmentCard.jsx";
import StatusBadge from "../components/common/StatusBadge.jsx";

export default function PatientDashboard() {
  const { user } = useAuth();
  const [appointments, setAppointments] = useState(null);
  const [notifications, setNotifications] = useState([]);

  const load = () => {
    api.get("/appointments/my").then((res) => setAppointments(res.data));
    api.get("/notifications").then((res) => setNotifications(res.data.slice(0, 5)));
  };

  useEffect(load, []);

  const cancel = async (id) => {
    await api.delete(`/appointments/${id}`);
    load();
  };

  if (!appointments) return <Spinner />;
  const today = new Date().toISOString().slice(0, 10);
  const upcoming = appointments.filter((a) => a.appointment_date >= today && a.status !== "CANCELLED");
  const past = appointments.filter((a) => a.appointment_date < today || a.status === "CANCELLED");

  return (
    <div className="max-w-7xl mx-auto px-4 py-10">
      <h1 className="text-2xl font-bold">
        Bonjour {user?.profile?.first_name} 👋
      </h1>
      <p className="text-slate-500 mt-1">Voici un aperçu de votre santé connectée.</p>

      <div className="grid md:grid-cols-3 gap-4 mt-8">
        <Link to="/doctors" className="card p-5 flex items-center gap-3 hover:shadow-md transition">
          <Search className="h-8 w-8 text-primary" />
          <div><p className="font-semibold">Rechercher un médecin</p><p className="text-sm text-slate-500">Par spécialité ou ville</p></div>
        </Link>
        <Link to="/chatbot" className="card p-5 flex items-center gap-3 hover:shadow-md transition">
          <Bot className="h-8 w-8 text-secondary" />
          <div><p className="font-semibold">Parler à MediBot</p><p className="text-sm text-slate-500">Vos questions santé</p></div>
        </Link>
        <div className="card p-5">
          <div className="flex items-center gap-2 font-semibold"><Bell className="h-5 w-5 text-primary" /> Notifications</div>
          {notifications.length === 0 ? (
            <p className="text-sm text-slate-500 mt-2">Aucune notification.</p>
          ) : (
            <ul className="mt-2 space-y-2 text-sm">
              {notifications.map((n) => (
                <li key={n.id} className={n.is_read ? "text-slate-400" : ""}>
                  <span className="font-medium">{n.title}</span> — {n.message}
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <h2 className="text-xl font-bold mt-10 mb-4 flex items-center gap-2">
        <CalendarDays className="h-6 w-6 text-primary" /> Rendez-vous à venir
      </h2>
      {upcoming.length === 0 ? (
        <EmptyState icon={CalendarDays} title="Aucun rendez-vous à venir"
          subtitle="Recherchez un médecin pour prendre rendez-vous." />
      ) : (
        <div className="grid md:grid-cols-2 gap-4">
          {upcoming.map((a) => (
            <AppointmentCard key={a.id} appointment={a}
              actions={
                a.status !== "COMPLETED" && (
                  <button onClick={() => cancel(a.id)}
                    className="text-sm text-rose-600 font-medium hover:underline">
                    Annuler
                  </button>
                )
              } />
          ))}
        </div>
      )}

      <h2 className="text-xl font-bold mt-10 mb-4">Historique</h2>
      {past.length === 0 ? (
        <p className="text-sm text-slate-500">Aucun rendez-vous passé.</p>
      ) : (
        <div className="grid md:grid-cols-2 gap-4">
          {past.map((a) => (
            <div key={a.id} className="card p-4 flex items-center justify-between opacity-75">
              <div>
                <p className="font-semibold">{a.doctor_name}</p>
                <p className="text-sm text-slate-500">{a.appointment_date} à {String(a.start_time).slice(0, 5)}</p>
              </div>
              <StatusBadge status={a.status} />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}