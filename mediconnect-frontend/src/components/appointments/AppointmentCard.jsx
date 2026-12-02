import { CalendarDays, Clock } from "lucide-react";
import StatusBadge from "../common/StatusBadge.jsx";

export default function AppointmentCard({ appointment, actions }) {
  return (
    <div className="card p-4 flex flex-col gap-2">
      <div className="flex items-center justify-between">
        <p className="font-semibold">
          {appointment.doctor_name || `Dr #${appointment.doctor_id}`}
        </p>
        <StatusBadge status={appointment.status} />
      </div>
      <p className="text-sm text-slate-500 flex items-center gap-1">
        <CalendarDays className="h-4 w-4" /> {appointment.appointment_date}
        <Clock className="h-4 w-4 ml-3" /> {String(appointment.start_time).slice(0, 5)}
      </p>
      {appointment.doctor_specialty && (
        <p className="text-sm text-slate-500">{appointment.doctor_specialty}</p>
      )}
      {appointment.patient_name && (
        <p className="text-sm text-slate-500">Patient : {appointment.patient_name}</p>
      )}
      {appointment.reason && <p className="text-sm text-slate-600">Motif : {appointment.reason}</p>}
      {actions && <div className="flex gap-2 mt-2">{actions}</div>}
    </div>
  );
}