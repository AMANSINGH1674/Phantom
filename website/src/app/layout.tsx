import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "PHANTOM — Federated RAG with Differential Privacy",
  description:
    "Privacy-preserving search across isolated data silos. Only noise-calibrated embeddings leave each silo. Raw data never transmitted.",
  keywords: [
    "federated learning",
    "differential privacy",
    "RAG",
    "retrieval augmented generation",
    "privacy preserving",
    "embeddings",
    "DP-SGD",
    "FedAvg",
  ],
  authors: [{ name: "Aman Singh", url: "https://github.com/AMANSINGH1674" }],
  openGraph: {
    title: "PHANTOM — Federated RAG with Differential Privacy",
    description:
      "Privacy-preserving search across isolated data silos without exposing raw documents.",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased dark`}
    >
      <body className="min-h-full flex flex-col bg-background text-foreground">
        {children}
      </body>
    </html>
  );
}
