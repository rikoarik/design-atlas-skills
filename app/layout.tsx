import type { Metadata } from "next";
import type { ReactNode } from "react";
import "lenis/dist/lenis.css";
import "./globals.css";
export const metadata:Metadata={
  title:"Dexotic Design Atlas — Make design intentional.",
  description:"A visual reference library and design workflow for AI agents, Figma, code, and motion. Browse references, build prompts, and install the universal design skill.",
  icons:{icon:"/atlas/icon.svg"},
};
export default function RootLayout({children}:{children:ReactNode}){
  return <html lang="en"><body>{children}</body></html>;
}
