import { useState } from "react";
import { useNavigate, useParams, useSearchParams, Link } from "react-router-dom";
import api from "../services/api.js";
import { useToast } from "../components/common/Toaster.jsx";
import Spinner from "../components/common/Spinner.jsx";
import { CheckCircle2 } from "lucide-react";

export default function Booking() {
  const { id } = useParams();
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const toast = useToast();
  const [reason, setReason] = useState("");
  const [loading, setLoading] = useState(false);
  const [done, setDone] = useState(null);
  const date = params.get("date");
  const time = params.get("time");

  const confirm = async () => {
    setLoading(true);
    try {
      const res = await api.post("/appointments", {
        doctor_id: Number(id),
        appointment_date: date,
        start_time: `${time}:00`,
        reason,
      });
      setDone(res.data);
    } catch (error) {
      toast(error.response?.data?.detail || "Ce créneau n'est plus disponible.", "error");
      navigate(`/doctors/${id}`);
    } finally {
      setLoading(false);
    }
  };

  if (done) {
    return (
      <div className="max-w-md mx-auto px-4 py-16 text-center">
        <CheckCircle2 className="h-16 w-16 text-emerald-500 mx-auto" />
        <h1 className="text-2xl font-bold mt-4">Rendez-vous demandé !</h1>
        <p className="text-slate-600 mt-2">
          {done.doctor_name} — {done.appointment_date} à {String(done.start_time).slice(0, 5)}.
          Le médecin doit maintenant confirmer votre demande.
        </p>
        <Link to="/dashboard/patient" className="btn-primary inline-block mt-6">
          Voir mes rendez-vous
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-lg mx-auto px-4 py-10">
      <h1 className="text-2xl font-bold">Confirmer la réservation</h1>
      <div className="card p-6 mt-6 space-y-3">
        <p><span className="font-medium">Date :</span> {date}</p>
        <p><span className="font-medium">Heure :</span> {time}</p>
        <div>
          <label className="label">Motif de consultation (optionnel)</label>
          <textarea
            className="input"
            rows={3}
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            placeholder="Décrivez brièvement la raison de votre visite…"
          />
        </div>
        <button onClick={confirm} disabled={loading} className="btn-primary w-full">
          {loading ? "Confirmation…" : "Confirmer le rendez-vous"}
        </button>
      </div>
      {loading && <Spinner label="Réservation en cours…" />}
    </div>
  );
}