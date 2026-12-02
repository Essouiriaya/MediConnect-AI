import { Link } from "react-router-dom";
import { MapPin, Stethoscope, Banknote } from "lucide-react";

export default function DoctorCard({ doctor }) {
  return (
    <div className="card p-5 flex flex-col gap-3 hover:shadow-md transition">
      <div className="flex items-start justify-between">
        <div>
          <h3 className="font-bold text-lg">
            Dr {doctor.first_name} {doctor.last_name}
          </h3>
          <p className="text-sm text-secondary font-medium flex items-center gap-1">
            <Stethoscope className="h-4 w-4" />
            {doctor.specialty?.name}
          </p>
        </div>
        <span className="text-sm font-semibold text-primary flex items-center gap-1">
          <Banknote className="h-4 w-4" />
          {doctor.consultation_fee} €
        </span>
      </div>
      <p className="text-sm text-slate-500 flex items-center gap-1">
        <MapPin className="h-4 w-4" /> {doctor.city}
        {doctor.clinic ? ` — ${doctor.clinic.name}` : ""}
      </p>
      <p className="text-sm text-slate-600 line-clamp-2">{doctor.bio}</p>
      <Link to={`/doctors/${doctor.id}`} className="btn-primary text-center text-sm mt-auto">
        Voir le profil
      </Link>
    </div>
  );
}