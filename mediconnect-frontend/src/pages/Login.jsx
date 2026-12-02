import { useForm } from "react-hook-form";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext.jsx";
import { useToast } from "../components/common/Toaster.jsx";

export default function Login() {
  const { register, handleSubmit } = useForm();
  const { login } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();

  const onSubmit = async (data) => {
    try {
      const me = await login(data.email, data.password);
      toast("Connexion réussie !");
      const routes = {
        PATIENT: "/dashboard/patient", DOCTOR: "/dashboard/doctor",
        SECRETARY: "/dashboard/secretary", ADMIN: "/dashboard/admin",
      };
      navigate(routes[me.role] || "/");
    } catch {
      toast("Email ou mot de passe incorrect.", "error");
    }
  };

  return (
    <div className="max-w-md mx-auto px-4 py-16">
      <div className="card p-8">
        <h1 className="text-2xl font-bold text-center">Connexion</h1>
        <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4">
          <div>
            <label className="label">Email</label>
            <input className="input" type="email" {...register("email", { required: true })} />
          </div>
          <div>
            <label className="label">Mot de passe</label>
            <input className="input" type="password" {...register("password", { required: true })} />
          </div>
          <button className="btn-primary w-full">Se connecter</button>
        </form>
        <p className="text-sm text-center mt-4 text-slate-500">
          Pas de compte ?{" "}
          <Link to="/register" className="text-primary font-medium">Créer un compte patient</Link>
        </p>
      </div>
    </div>
  );
}