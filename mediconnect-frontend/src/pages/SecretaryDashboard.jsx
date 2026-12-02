import { useEffect, useState } from "react";
import { CalendarDays } from "lucide-react";
import api from "../services/api.js";
import Spinner from "../components/common/Spinner.jsx";
import { useToast } from "../components/common/Toaster.jsx";

export default function SecretaryDashboard() {
  const toast = useToast();
  const [appointments, setAppointments] = useState(null);

  const load = () => api.get("/appointments/my").then((res) => setAppointments(res.data));
  useEffect(() => { load(); }, []);

  const setStatus = async (id, status) => {
    try {
      await api.patch(`/appointments/${id}/status`, { status });
      toast("Statut mis à jour.");
      load();
    } catch (e) {
      toast(e.response?.data?.detail || "Action impossible.", "error");
    }
  };

  if (!appointments) return <Spinner />;
  const today = new Date().toISOString().slice(0, 10);

  return (
    <div className="max-w-7xl mx-auto px-4 py-10">
      <h1 className="text-2xl font-bold">Espace secrétaire</h1>
      <p className="text-slate-500 mt-1">Gestion des rendez-vous du cabinet.</p>

      <h2 className="text-xl font-bold mt-8 mb-4 flex items-center gap-2">
        <CalendarDays className="h-6 w-6 text-primary" /> Aujourd'hui ({today})
      </h2>
      <div className="grid md:grid-cols-2 gap-4">
        {appointments.filter((a) => a.appointment_date === today).length === 0 && (
          <p className="text-sm text-slate-500">Aucun rendez-vous aujourd'hui.</p>
        )}
        {appointments.filter((a) => a.appointment_date === today).map((a) => (
          <div key={a.id} className="card p-4">
            <p className="font-semibold">{a.patient_name} — {a.doctor_name}</p>
            <p className="text-sm text-slate-500">{a.appointment_date} à {String(a.start_time).slice(0, 5)} — {a.status}</p>
            {a.reason && <p className="text-sm text-slate-600">Motif : {a.reason}</p>}
            <div className="flex gap-2 mt-2">
              {a.status === "PENDING" && (
                <button onClick={() => setStatus(a.id, "CONFIRMED")} className="text-sm text-emerald-600 font-medium hover:underline">Confirmer</button>
              )}
              {a.status !== "CANCELLED" && a.status !== "COMPLETED" && (
                <button onClick={() => setStatus(a.id, "CANCELLED")} className="text-sm text-rose-600 font-medium hover:underline">Annuler</button>
              )}
            </div>
          </div>
        ))}
      </div>

      <h2 className="text-xl font-bold mt-10 mb-4">Tous les rendez-vous</h2>
      <div className="card overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-left">
            <tr>
              <th className="px-4 py-3">Date</th><th className="px-4 py-3">Heure</th>
              <th className="px-4 py-3">Patient</th><th className="px-4 py-3">Médecin</th>
              <th className="px-4 py-3">Statut</th>
            </tr>
          </thead>
          <tbody>
            {appointments.map((a) => (
              <tr key={a.id} className="border-t border-slate-100">
                <td className="px-4 py-3">{a.appointment_date}</td>
                <td className="px-4 py-3">{String(a.start_time).slice(0, 5)}</td>
                <td className="px-4 py-3">{a.patient_name}</td>
                <td className="px-4 py-3">{a.doctor_name}</td>
                <td className="px-4 py-3">{a.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}