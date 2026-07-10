import type { Metadata } from "next";

import { AtlasToastProvider } from "@/components/toast-provider";

import "./globals.css";

export const metadata: Metadata = {
  title: "Atlas",
  description: "Operations system for wholesale distributors.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>
        <AtlasToastProvider>{children}</AtlasToastProvider>
      </body>
    </html>
  );
}
