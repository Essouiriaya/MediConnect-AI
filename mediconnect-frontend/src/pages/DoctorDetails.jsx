import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { MapPin, Banknote, Phone } from "lucide-react";
import api from "../services/api.js";
import Spinner from "../components/common/Spinner.jsx";
import { useAuth } from "../contexts/AuthContext.jsx";

function nextWeekdays(count = 14) {
  const days = [];
  let d = new Date();
  while (days.length < count) {
    d.setDate(d.getDate() + 1);
    if (d.getDay() !== 0 && d.getDay() !== 6) {
      days.push(d.toISOString().slice(0, 10));
    }
  }
  return days;
}

export default function DoctorDetails() {
  const { id } = useParams();
  const { user } = useAuth();
  const [doctor, setDoctor] = useState(null);
  const [date, setDate] = useState(null);
  const [slots, setSlots] = useState([]);
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    api.get(`/doctors/${id}`).then((res) => setDoctor(res.data));
  }, [id]);

  useEffect(() => {
    if (!date) return;
    setSelected(null);
    api.get(`/doctors/${id}/availability`, { params: { date } })
      .then((res) => setSlots(res.data.map((s) => s.time)));
  }, [date, id]);

  if (!doctor) return <Spinner />;

  return (
    <div className="max-w-4xl mx-auto px-4 py-10">
      <div className="card p-6">
        <h1 className="text-2xl font-bold">
          Dr {doctor.first_name} {doctor.last_name}
        </h1>
        <p className="text-secondary font-medium mt-1">{doctor.specialty?.name}</p>
        <div className="mt-4 space-y-2 text-sm text-slate-600">
          <p className="flex items-center gap-2"><MapPin className="h-4 w-4" /> {doctor.city} {doctor.clinic && `— ${doctor.clinic.name}`}</p>
          <p className="flex items-center gap-2"><Banknote className="h-4 w-4" /> Consultation : {doctor.consultation_fee} €</p>
          {doctor.phone && <p className="flex items-center gap-2"><Phone className="h-4 w-4" /> {doctor.phone}</p>}
        </div>
        <p className="mt-4 text-slate-600 text-sm leading-relaxed">{doctor.bio}</p>
      </div>

      <h2 className="text-xl font-bold mt-8 mb-4">Prendre rendez-vous</h2>
      {!user && (
        <div className="card p-4 mb-4 text-sm text-slate-600">
          Vous devez être connecté pour réserver.{" "}
          <Link to="/login" className="text-primary font-medium">Se connecter</Link>
        </div>
      )}
      <div className="flex gap-2 overflow-x-auto pb-2">
        {nextWeekdays().map((d) => (
          <button
            key={d}
            onClick={() => setDate(d)}
            className={`px-4 py-2 rounded-xl text-sm font-medium whitespace-nowrap ${
              date === d ? "bg-primary text-white" : "bg-white border border-slate-200 hover:border-primary"
            }`}
          >
            {new Date(d + "T00:00:00").toLocaleDateString("fr-FR", { weekday: "short", day: "numeric", month: "short" })}
          </button>
        ))}
      </div>

      {date && (
        <div className="mt-4">
          {slots.length === 0 ? (
            <p className="text-sm text-slate-500">Aucun créneau disponible ce jour.</p>
          ) : (
            <div className="flex flex-wrap gap-2">
              {slots.map((s) => (
                <button
                  key={s}
                  onClick={() => setSelected(s)}
                  className={`px-4 py-2 rounded-xl text-sm font-medium ${
                    selected === s ? "bg-secondary text-white" : "bg-white border border-slate-200 hover:border-secondary"
                  }`}
                >
                  {s}
                </button>
              ))}
            </div>
          )}
        </div>
      )}

      {selected && (
        <Link
          to={`/booking/${doctor.id}?date=${date}&time=${selected}`}
          className="btn-primary inline-block mt-6"
        >
          Continuer vers la réservation ({selected})
        </Link>
      )}
    </div>
  );
}