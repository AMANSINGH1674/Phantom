import { Navbar } from "@/components/navbar";
import { Hero } from "@/components/hero";
import { Features } from "@/components/features";
import { HowItWorks } from "@/components/how-it-works";
import { PrivacyDeepDive } from "@/components/privacy-deep-dive";
import { ScalingChart } from "@/components/scaling-chart";
import { Architecture } from "@/components/architecture";
import { Quickstart } from "@/components/quickstart";
import { LiveDemo } from "@/components/live-demo";
import { Research } from "@/components/research";
import { Footer } from "@/components/footer";

export default function Home() {
  return (
    <div className="min-h-screen bg-background">
      <Navbar />
      <main>
        <Hero />
        <div className="section-divider" />
        <Features />
        <div className="section-divider" />
        <HowItWorks />
        <div className="section-divider" />
        <PrivacyDeepDive />
        <div className="section-divider" />
        <ScalingChart />
        <div className="section-divider" />
        <Architecture />
        <div className="section-divider" />
        <Quickstart />
        <div className="section-divider" />
        <LiveDemo />
        <div className="section-divider" />
        <Research />
      </main>
      <div className="section-divider" />
      <Footer />
    </div>
  );
}
