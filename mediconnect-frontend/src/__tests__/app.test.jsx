import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import { MemoryRouter } from "react-router-dom";
import Navbar from "../components/layout/Navbar.jsx";
import StatusBadge from "../components/common/StatusBadge.jsx";
import { ToastProvider } from "../components/common/Toaster.jsx";
import { AuthProvider } from "../contexts/AuthContext.jsx";

describe("Composants de base", () => {
  it("affiche la barre de navigation avec le nom du produit", () => {
    render(
      <MemoryRouter>
        <ToastProvider>
          <AuthProvider>
            <Navbar />
          </AuthProvider>
        </ToastProvider>
      </MemoryRouter>
    );
    expect(screen.getByText("MediConnect AI")).toBeTruthy();
    expect(screen.getByText("Trouver un médecin")).toBeTruthy();
  });

  it("affiche le bon libellé pour chaque statut", () => {
    const { rerender } = render(<StatusBadge status="CONFIRMED" />);
    expect(screen.getByText("Confirmé")).toBeTruthy();
    rerender(<StatusBadge status="CANCELLED" />);
    expect(screen.getByText("Annulé")).toBeTruthy();
  });
});