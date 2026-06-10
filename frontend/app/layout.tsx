import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Kindred Care",
  description: "A calm daily care companion for older adults and their families.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <a className="skip-link" href="#main-content">
          Skip to main content
        </a>
        {children}
      </body>
    </html>
  );
}
