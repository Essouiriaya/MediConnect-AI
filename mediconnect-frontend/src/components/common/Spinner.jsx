export default function Spinner({ label = "Chargement…" }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 gap-3">
      <div className="h-10 w-10 animate-spin rounded-full border-4 border-primary border-t-transparent" />
      <p className="text-slate-500 text-sm">{label}</p>
    </div>
  );
}