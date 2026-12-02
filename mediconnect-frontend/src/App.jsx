import { Routes, Route } from "react-router-dom";
import Navbar from "./components/layout/Navbar.jsx";
import Footer from "./components/layout/Footer.jsx";
import ProtectedRoute from "./components/layout/ProtectedRoute.jsx";
import Home from "./pages/Home.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import Doctors from "./pages/Doctors.jsx";
import DoctorDetails from "./pages/DoctorDetails.jsx";
import Booking from "./pages/Booking.jsx";
import Chatbot from "./pages/Chatbot.jsx";
import PatientDashboard from "./pages/PatientDashboard.jsx";
import DoctorDashboard from "./pages/DoctorDashboard.jsx";
import SecretaryDashboard from "./pages/SecretaryDashboard.jsx";
import AdminDashboard from "./pages/AdminDashboard.jsx";

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/doctors" element={<Doctors />} />
          <Route path="/doctors/:id" element={<DoctorDetails />} />
          <Route path="/chatbot" element={<Chatbot />} />
          <Route path="/booking/:id" element={
            <ProtectedRoute roles={["PATIENT"]}><Booking /></ProtectedRoute>
          } />
          <Route path="/dashboard/patient" element={
            <ProtectedRoute roles={["PATIENT"]}><PatientDashboard /></ProtectedRoute>
          } />
          <Route path="/dashboard/doctor" element={
            <ProtectedRoute roles={["DOCTOR"]}><DoctorDashboard /></ProtectedRoute>
          } />
          <Route path="/dashboard/secretary" element={
            <ProtectedRoute roles={["SECRETARY"]}><SecretaryDashboard /></ProtectedRoute>
          } />
          <Route path="/dashboard/admin" element={
            <ProtectedRoute roles={["ADMIN"]}><AdminDashboard /></ProtectedRoute>
          } />
          <Route path="*" element={
            <div className="text-center py-24"><h1 className="text-2xl font-bold">Page introuvable</h1></div>
          } />
        </Routes>
      </main>
      <Footer />
    </div>
  );
}