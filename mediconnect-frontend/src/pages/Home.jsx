import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Search, CalendarCheck, MessageSquareText, Stethoscope, Bot } from "lucide-react";
import api from "../services/api.js";
import DoctorCard from "../components/doctors/DoctorCard.jsx";
import Spinner from "../components/common/Spinner.jsx";

export default function Home() {
  const [doctors, setDoctors] = useState(null);
  const [search, setSearch] = useState("");

  useEffect(() => {
    api.get("/doctors").then((res) => setDoctors(res.data.slice(0, 3)));
  }, []);

  return (
    <div>
      {/* Hero */}
      <section className="bg-gradient-to-br from-primary to-blue-800 text-white">
        <div className="max-w-7xl mx-auto px-4 py-20 text-center">
          <h1 className="text-4xl md:text-5xl font-extrabold leading-tight">
            Votre santé, connectée et simplifiée
          </h1>
          <p className="mt-4 text-lg text-blue-100 max-w-2xl mx-auto">
            Prenez rendez-vous avec les meilleurs médecins et obtenez des
            informations de santé fiables grâce à notre assistant IA.
          </p>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              window.location.href = `/doctors?q=${encodeURIComponent(search)}`;
            }}
            className="mt-8 max-w-xl mx-auto flex gap-2"
          >
            <input
              className="input text-slate-900 flex-1"
              placeholder="Nom du médecin, spécialité, ville…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <button className="btn-secondary flex items-center gap-2">
              <Search className="h-5 w-5" /> Rechercher
            </button>
          </form>
        </div>
      </section>

      {/* Comment ça marche */}
      <section className="max-w-7xl mx-auto px-4 py-16">
        <h2 className="text-2xl font-bold text-center mb-10">Comment ça marche ?</h2>
        <div className="grid md:grid-cols-3 gap-6">
          {[
            { icon: Search, title: "1. Recherchez", text: "Trouvez un médecin par spécialité, ville ou nom." },
            { icon: CalendarCheck, title: "2. Réservez", text: "Choisissez le créneau qui vous convient en quelques clics." },
            { icon: MessageSquareText, title: "3. Restez informé", text: "Posez vos questions à MediBot, notre assistant IA." },
          ].map((s) => (
            <div key={s.title} className="card p-6 text-center">
              <s.icon className="h-10 w-10 text-secondary mx-auto" />
              <h3 className="font-bold mt-4">{s.title}</h3>
              <p className="text-sm text-slate-500 mt-2">{s.text}</p>
            </div>
          ))}
        </div>
      </section>

      {/* MediBot */}
      <section className="bg-white border-y border-slate-100">
        <div className="max-w-7xl mx-auto px-4 py-16 grid md:grid-cols-2 gap-10 items-center">
          <div>
            <h2 className="text-2xl font-bold flex items-center gap-2">
              <Bot className="h-8 w-8 text-secondary" /> MediBot, votre assistant santé
            </h2>
            <p className="mt-4 text-slate-600">
              Basé sur une architecture RAG et des documents de référence fiables,
              MediBot répond à vos questions de santé en langage simple — sans jamais
              remplacer votre médecin.
            </p>
            <Link to="/chatbot" className="btn-primary inline-block mt-6">
              Discuter avec MediBot
            </Link>
          </div>
          <div className="card p-6 space-y-3">
            <div className="bg-slate-100 rounded-2xl rounded-tl-sm p-3 text-sm w-fit">
              Quels sont les signes d'alerte cardiovasculaires ?
            </div>
            <div className="bg-primary text-white rounded-2xl rounded-tr-sm p-3 text-sm ml-auto w-fit">
              Douleur thoracique persistante, difficulté respiratoire, perte de
              connaissance : appelez immédiatement le 15.
            </div>
          </div>
        </div>
      </section>

      {/* Médecins à la une */}
      <section className="max-w-7xl mx-auto px-4 py-16">
        <h2 className="text-2xl font-bold mb-8 flex items-center gap-2">
          <Stethoscope className="h-7 w-7 text-secondary" /> Nos médecins
        </h2>
        {!doctors ? <Spinner /> : (
          <div className="grid md:grid-cols-3 gap-6">
            {doctors.map((d) => <DoctorCard key={d.id} doctor={d} />)}
          </div>
        )}
        <div className="text-center mt-8">
          <Link to="/doctors" className="btn-secondary">Voir tous les médecins</Link>
        </div>
      </section>
    </div>
  );
}