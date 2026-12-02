import { HeartPulse } from "lucide-react";

export default function Footer() {
  return (
    <footer className="bg-slate-900 text-slate-300 mt-20">
      <div className="max-w-7xl mx-auto px-4 py-12 grid md:grid-cols-3 gap-8">
        <div>
          <div className="flex items-center gap-2 font-bold text-white text-lg">
            <HeartPulse className="h-6 w-6 text-secondary" /> MediConnect AI
          </div>
          <p className="text-sm mt-3">Votre santé, connectée et simplifiée.</p>
        </div>
        <div>
          <h4 className="font-semibold text-white mb-3">Services</h4>
          <ul className="space-y-2 text-sm">
            <li>Prise de rendez-vous en ligne</li>
            <li>Recherche de médecins</li>
            <li>Assistant d'information MediBot</li>
          </ul>
        </div>
        <div>
          <h4 className="font-semibold text-white mb-3">Important</h4>
          <p className="text-sm">
            MediConnect AI ne remplace pas un avis médical. En cas d'urgence,
            contactez le 15, le 18 ou le 112.
          </p>
        </div>
      </div>
    </footer>
  );
}