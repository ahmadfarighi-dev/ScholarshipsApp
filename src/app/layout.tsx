import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Scholarships App",
  description: "Private-use scholarship discovery & application prep",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-zinc-50 text-zinc-900">
        <div className="mx-auto max-w-5xl p-6">
          <header className="mb-6 flex items-center justify-between">
            <div className="text-lg font-semibold">Scholarships</div>
            <nav className="flex gap-4 text-sm text-zinc-600">
              <a className="hover:text-zinc-900" href="/">
                Scholarships
              </a>
              <a className="hover:text-zinc-900" href="/students">
                Students
              </a>
            </nav>
          </header>
          {children}
        </div>
      </body>
    </html>
  );
}

