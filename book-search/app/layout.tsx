import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Book Finder — Your reading room",
  description: "Find your next read. Explore your book collection by title, category, price and star rating.",
  icons: { icon: "/favicon.svg" },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
