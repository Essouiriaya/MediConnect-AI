import { useForm } from "react-hook-form";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext.jsx";
import { useToast } from "../components/common/Toaster.jsx";

export default function Register() {
  const { register, handleSubmit, formState: { errors } } = useForm();
  const { register: registerUser } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();

  const onSubmit = async (data) => {
    try {
      await registerUser(data);
      toast("Compte créé avec succès !");
      navigate("/dashboard/patient");
    } catch (error) {
      const detail = error.response?.data?.detail;
      toast(Array.isArray(detail) ? "Formulaire invalide." : detail || "Erreur d'inscription.", "error");
    }
  };

  return (
    <div className="max-w-md mx-auto px-4 py-16">
      <div className="card p-8">
        <h1 className="text-2xl font-bold text-center">Créer un compte patient</h1>
        <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="label">Prénom</label>
              <input className="input" {...register("first_name", { required: "Requis" })} />
              {errors.first_name && <p className="text-rose-600 text-xs mt-1">{errors.first_name.message}</p>}
            </div>
            <div>
              <label className="label">Nom</label>
              <input className="input" {...register("last_name", { required: "Requis" })} />
              {errors.last_name && <p className="text-rose-600 text-xs mt-1">{errors.last_name.message}</p>}
            </div>
          </div>
          <div>
            <label className="label">Email</label>
            <input className="input" type="email" {...register("email", { required: "Requis" })} />
          </div>
          <div>
            <label className="label">Mot de passe (8 caractères min.)</label>
            <input className="input" type="password" {...register("password", { required: "Requis", minLength: { value: 8, message: "8 caractères minimum" } })} />
            {errors.password && <p className="text-rose-600 text-xs mt-1">{errors.password.message}</p>}
          </div>
          <div>
            <label className="label">Téléphone (optionnel)</label>
            <input className="input" {...register("phone")} />
          </div>
          <button className="btn-primary w-full">S'inscrire</button>
        </form>
        <p className="text-sm text-center mt-4 text-slate-500">
          Déjà inscrit ? <Link to="/login" className="text-primary font-medium">Se connecter</Link>
        </p>
      </div>
    </div>
  );
}