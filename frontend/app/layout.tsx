import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'Grock - Grocery Shopping Assistant',
  description: 'Your friendly AI grocery shopping assistant with recipe-based shopping',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gradient-to-b from-grock-50 to-white">
        {children}
      </body>
    </html>
  );
}
