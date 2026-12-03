import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import api from "../services/api.js";
import DoctorCard from "../components/doctors/DoctorCard.jsx";
import Spinner from "../components/common/Spinner.jsx";
import EmptyState from "../components/common/EmptyState.jsx";
import { Search } from "lucide-react";

export default function Doctors() {
  const [params, setParams] = useSearchParams();
  const [doctors, setDoctors] = useState(null);
  const [specialties, setSpecialties] = useState([]);
  const [filters, setFilters] = useState({
    q: params.get("q") || "",
    specialty_id: "",
    city: "",
  });

  useEffect(() => {
    const loadData = async () => {
      try {
        const [doctorsRes, specialtiesRes] = await Promise.all([
          api.get("/doctors"),
          api.get("/doctors/specialties/list"),
        ]);

        setDoctors(doctorsRes.data);
        setSpecialties(specialtiesRes.data);
      } catch (error) {
        console.error("Erreur lors du chargement des médecins :", error);
        setDoctors([]);
        setSpecialties([]);
      }
    };

    loadData();
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 py-10">
      <h1 className="text-2xl font-bold mb-6">Trouver un médecin</h1>

      <div className="card p-4 grid md:grid-cols-4 gap-3 mb-8">
        <input
          className="input"
          placeholder="Nom du médecin"
          value={filters.q}
          onChange={(e) => setFilters({ ...filters, q: e.target.value })}
        />
        <select
          className="input"
          value={filters.specialty_id}
          onChange={(e) => setFilters({ ...filters, specialty_id: e.target.value })}
        >
          <option value="">Toutes spécialités</option>
          {specialties.map((s) => (
            <option key={s.id} value={s.id}>{s.name}</option>
          ))}
        </select>
        <input
          className="input"
          placeholder="Ville"
          value={filters.city}
          onChange={(e) => setFilters({ ...filters, city: e.target.value })}
        />
        <button
          className="btn-primary flex items-center justify-center gap-2"
          onClick={() => setParams(filters)}
        >
          <Search className="h-4 w-4" /> Rechercher
        </button>
      </div>

      {!doctors ? (
        <Spinner />
      ) : doctors.length === 0 ? (
        <EmptyState icon={Search} title="Aucun médecin trouvé"
          subtitle="Essayez d'ajuster vos critères de recherche." />
      ) : (
        <div className="grid md:grid-cols-3 gap-6">
          {doctors.map((d) => <DoctorCard key={d.id} doctor={d} />)}
        </div>
      )}
    </div>
  );
}