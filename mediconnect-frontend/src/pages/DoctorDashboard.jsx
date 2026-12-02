import { useEffect, useState } from "react";
import { CalendarDays, Plus } from "lucide-react";
import api from "../services/api.js";
import { useAuth } from "../contexts/AuthContext.jsx";
import Spinner from "../components/common/Spinner.jsx";
import { useToast } from "../components/common/Toaster.jsx";

const DAYS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"];

export default function DoctorDashboard() {
  const { user } = useAuth();
  const toast = useToast();
  const [appointments, setAppointments] = useState(null);
  const [tab, setTab] = useState("today");
  const [form, setForm] = useState({ day_of_week: 0, start_time: "09:00", end_time: "12:00" });
  const [unavail, setUnavail] = useState({ start_date: "", end_date: "", reason: "" });

  const load = () => api.get("/doctors/me/appointments").then((res) => setAppointments(res.data));
  useEffect(() => { load(); }, []);

  const setStatus = async (id, status) => {
    try {
        await api.patch(`/appointments/${id}/status`, { status });
        //              ✅ pas de "/api" : baseURL = "/api" déjà
        toast(`Rendez-vous ${status.toLowerCase()}.`);
        load();
    } catch (e) {
        toast(e.response?.data?.detail || "Action impossible.", "error");
    }
    };

  const addAvailability = async () => {
    try {
      await api.post("/doctors/me/availability", {
        day_of_week: Number(form.day_of_week),
        start_time: `${form.start_time}:00`,
        end_time: `${form.end_time}:00`,
      });
      toast("Disponibilité ajoutée.");
    } catch (e) {
      toast(e.response?.data?.detail || "Erreur.", "error");
    }
  };

  const addUnavailability = async () => {
    try {
      await api.post("/doctors/me/unavailability", unavail);
      toast("Indisponibilité ajoutée.");
    } catch (e) {
      toast(e.response?.data?.detail || "Erreur.", "error");
    }
  };

  if (!appointments) return <Spinner />;
  const today = new Date().toISOString().slice(0, 10);
  const filtered = tab === "today"
    ? appointments.filter((a) => a.date === today && a.status !== "CANCELLED")
    : tab === "upcoming"
      ? appointments.filter((a) => a.date >= today && a.status !== "CANCELLED")
      : appointments;

  return (
    <div className="max-w-7xl mx-auto px-4 py-10">
      <h1 className="text-2xl font-bold">Tableau de bord médecin</h1>
      <p className="text-slate-500 mt-1">Dr {user?.profile?.first_name} {user?.profile?.last_name}</p>

      <div className="flex gap-2 mt-6">
        {[["today", "Aujourd'hui"], ["upcoming", "À venir"], ["all", "Tous"]].map(([key, label]) => (
          <button key={key} onClick={() => setTab(key)}
            className={`px-4 py-2 rounded-xl text-sm font-medium ${tab === key ? "bg-primary text-white" : "bg-white border border-slate-200"}`}>
            {label}
          </button>
        ))}
      </div>

      <div className="grid md:grid-cols-2 gap-4 mt-6">
        {filtered.length === 0 && <p className="text-sm text-slate-500">Aucun rendez-vous.</p>}
        {filtered.map((a) => (
          <div key={a.id} className="card p-4">
            <div className="flex items-center justify-between">
              <p className="font-semibold">{a.patient_name}</p>
              <span className={`text-xs font-semibold px-2 py-1 rounded-full ${
                a.status === "CONFIRMED" ? "bg-emerald-100 text-emerald-800"
                : a.status === "PENDING" ? "bg-amber-100 text-amber-800"
                : a.status === "COMPLETED" ? "bg-sky-100 text-sky-800" : "bg-rose-100 text-rose-800"}`}>
                {a.status}
              </span>
            </div>
            <p className="text-sm text-slate-500 mt-1 flex items-center gap-1">
              <CalendarDays className="h-4 w-4" /> {a.date} à {String(a.start_time).slice(0, 5)}
            </p>
            {a.patient_phone && <p className="text-sm text-slate-500">{a.patient_phone}</p>}
            {a.reason && <p className="text-sm text-slate-600 mt-1">Motif : {a.reason}</p>}
            <div className="flex gap-2 mt-3">
              {a.status === "PENDING" && (
                <>
                  <button onClick={() => setStatus(a.id, "CONFIRMED")} className="text-sm font-medium text-emerald-600 hover:underline">Confirmer</button>
                  <button onClick={() => setStatus(a.id, "CANCELLED")} className="text-sm font-medium text-rose-600 hover:underline">Rejeter</button>
                </>
              )}
              {a.status === "CONFIRMED" && (
                <button onClick={() => setStatus(a.id, "COMPLETED")} className="text-sm font-medium text-sky-600 hover:underline">Marquer terminé</button>
              )}
            </div>
          </div>
        ))}
      </div>

      <h2 className="text-xl font-bold mt-12 mb-4">Gérer mes disponibilités</h2>
      <div className="grid md:grid-cols-2 gap-4">
        <div className="card p-5">
          <h3 className="font-semibold flex items-center gap-2"><Plus className="h-5 w-5 text-primary" /> Horaire hebdomadaire</h3>
          <div className="mt-4 space-y-3">
            <select className="input" value={form.day_of_week}
              onChange={(e) => setForm({ ...form, day_of_week: e.target.value })}>
              {DAYS.map((d, i) => <option key={d} value={i}>{d}</option>)}
            </select>
            <div className="flex gap-2">
              <input type="time" className="input" value={form.start_time}
                onChange={(e) => setForm({ ...form, start_time: e.target.value })} />
              <input type="time" className="input" value={form.end_time}
                onChange={(e) => setForm({ ...form, end_time: e.target.value })} />
            </div>
            <button onClick={addAvailability} className="btn-primary w-full">Ajouter</button>
          </div>
        </div>
        <div className="card p-5">
          <h3 className="font-semibold flex items-center gap-2"><Plus className="h-5 w-5 text-secondary" /> Période d'indisponibilité</h3>
          <div className="mt-4 space-y-3">
            <input type="date" className="input" value={unavail.start_date}
              onChange={(e) => setUnavail({ ...unavail, start_date: e.target.value })} />
            <input type="date" className="input" value={unavail.end_date}
              onChange={(e) => setUnavail({ ...unavail, end_date: e.target.value })} />
            <input className="input" placeholder="Motif (optionnel)" value={unavail.reason}
              onChange={(e) => setUnavail({ ...unavail, reason: e.target.value })} />
            <button onClick={addUnavailability} className="btn-secondary w-full">Ajouter</button>
          </div>
        </div>
      </div>
    </div>
  );
}