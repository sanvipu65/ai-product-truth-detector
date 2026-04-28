import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({
  variable: "--font-sans",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Truth Detector | Analyze Product Reviews with AI",
  description: "Detect fake reviews, discover real pros and cons, and get an honest AI-driven truth score before you buy.",
  keywords: ["review analyzer", "fake review detector", "truth score", "amazon review analyzer"],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.variable} min-h-screen flex flex-col antialiased`}>
        {children}
      </body>
    </html>
  );
}
