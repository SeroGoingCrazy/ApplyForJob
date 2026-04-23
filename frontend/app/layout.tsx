import type { Metadata } from "next";
import "./globals.css";
import { NavBar } from "./nav";

export const metadata: Metadata = {
  title: "Apply4Job",
  description: "AI-powered job hunting assistant",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full flex flex-col bg-[var(--background)] text-gray-900">
        <NavBar />
        <main className="flex-1 px-6 py-8">{children}</main>
      </body>
    </html>
  );
}
