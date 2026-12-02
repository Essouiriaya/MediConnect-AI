import { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from "recharts";
import { Users, Stethoscope, CalendarDays, Clock } from "lucide-react";
import api from "../services/api.js";
import Spinner from "../components/common/Spinner.jsx";
import { useToast } from "../components/common/Toaster.jsx";

const STATUS_COLORS = { PENDING: "#f59e0b", CONFIRMED: "#10b981", CANCELLED: "#f43f5e", COMPLETED: "#0ea5e9" };

export default function AdminDashboard() {
  const toast = useToast();
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState(null);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");

  const loadStats = () => api.get("/admin/dashboard").then((res) => setStats(res.data));
  const loadUsers = () =>
    api.get("/admin/users", { params: { page, search } }).then((res) => setUsers(res.data));

  useEffect(() => { loadStats(); }, []);
  useEffect(() => { loadUsers(); }, [page, search]);

  const toggle = async (id) => {
    await api.patch(`/admin/users/${id}/toggle-active`);
    toast("Compte mis à jour.");
    loadUsers();
  };

  if (!stats) return <Spinner />;

  const statusData = Object.entries(stats.appointments_by_status).map(([name, value]) => ({ name, value }));

  return (
    <div className="max-w-7xl mx-auto px-4 py-10">
      <h1 className="text-2xl font-bold">Administration</h1>

      <div className="grid md:grid-cols-4 gap-4 mt-8">
        {[
          { icon: Users, label: "Patients", value: stats.total_patients },
          { icon: Stethoscope, label: "Médecins", value: stats.total_doctors },
          { icon: CalendarDays, label: "Rendez-vous", value: stats.total_appointments },
          { icon: Clock, label: "En attente", value: stats.pending_appointments },
        ].map((c) => (
          <div key={c.label} className="card p-5 flex items-center gap-4">
            <c.icon className="h-8 w-8 text-primary" />
            <div>
              <p className="text-2xl font-bold">{c.value}</p>
              <p className="text-sm text-slate-500">{c.label}</p>
            </div>
          </div>
        ))}
      </div>

      <div className="grid md:grid-cols-2 gap-6 mt-8">
        <div className="card p-5">
          <h3 className="font-semibold mb-4">Rendez-vous par statut</h3>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie data={statusData} dataKey="value" nameKey="name" outerRadius={80} label>
                {statusData.map((s) => <Cell key={s.name} fill={STATUS_COLORS[s.name] || "#94a3b8"} />)}
              </Pie>
              <Tooltip /><Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="card p-5">
          <h3 className="font-semibold mb-4">Rendez-vous — 14 derniers jours</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={stats.appointments_by_day}>
              <XAxis dataKey="date" tick={{ fontSize: 10 }} angle={-30} textAnchor="end" height={60} />
              <YAxis allowDecimals={false} /><Tooltip />
              <Bar dataKey="count" fill="#2563EB" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <h2 className="text-xl font-bold mt-10 mb-4">Gestion des utilisateurs</h2>
      <input className="input max-w-sm mb-4" placeholder="Rechercher par email…"
        value={search} onChange={(e) => { setSearch(e.target.value); setPage(1); }} />
      {users && (
        <>
          <div className="card overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-slate-50 text-left">
                <tr><th className="px-4 py-3">Email</th><th className="px-4 py-3">Rôle</th>
                  <th className="px-4 py-3">Statut</th><th className="px-4 py-3">Action</th></tr>
              </thead>
              <tbody>
                {users.items.map((u) => (
                  <tr key={u.id} className="border-t border-slate-100">
                    <td className="px-4 py-3">{u.email}</td>
                    <td className="px-4 py-3">{u.role}</td>
                    <td className="px-4 py-3">{u.is_active ? "Actif" : "Désactivé"}</td>
                    <td className="px-4 py-3">
                      <button onClick={() => toggle(u.id)} className="text-primary font-medium hover:underline">
                        {u.is_active ? "Désactiver" : "Activer"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="flex gap-2 mt-4 items-center">
            <button disabled={page <= 1} onClick={() => setPage(page - 1)}
              className="px-4 py-2 rounded-xl bg-white border border-slate-200 disabled:opacity-40">Précédent</button>
            <span className="text-sm text-slate-500">Page {page} / {Math.max(1, Math.ceil(users.total / users.size))}</span>
            <button disabled={page * users.size >= users.total} onClick={() => setPage(page + 1)}
              className="px-4 py-2 rounded-xl bg-white border border-slate-200 disabled:opacity-40">Suivant</button>
          </div>
        </>
      )}
    </div>
  );
}