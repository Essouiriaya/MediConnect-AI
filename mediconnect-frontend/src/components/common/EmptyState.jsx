export default function EmptyState({ icon: Icon, title, subtitle }) {
  return (
    <div className="card p-10 flex flex-col items-center text-center gap-2">
      {Icon && <Icon className="h-10 w-10 text-slate-300" />}
      <h3 className="font-semibold text-slate-700">{title}</h3>
      {subtitle && <p className="text-sm text-slate-500">{subtitle}</p>}
    </div>
  );
}