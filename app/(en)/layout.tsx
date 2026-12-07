import type {ReactNode} from "react";
import {pageMetadata} from "@/lib/seo";
import "lenis/dist/lenis.css";
import "../globals.css";
export const metadata=pageMetadata("en");
export default function Layout({children}:{children:ReactNode}){return <html lang="en"><body>{children}</body></html>}
