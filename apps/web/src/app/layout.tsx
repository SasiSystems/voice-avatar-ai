import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Voice Avatar AI",
  description: "A browser based voice conversation with a 3D avatar.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}