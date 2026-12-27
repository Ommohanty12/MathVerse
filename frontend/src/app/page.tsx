import { Navbar } from "@/components/Navbar";
import { LandingPage } from "@/components/LandingPage";

export default function HomePage() {
  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <LandingPage />
    </div>
  );
}
