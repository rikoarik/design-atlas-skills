"use client";
import type { ButtonHTMLAttributes, ReactNode } from "react";
import { ArrowUpRight, Check, Copy } from "lucide-react";
import { useEffect, useState } from "react";
import {useLocale} from "./use-locale";

export function Button({variant="outline",small=false,className="",...props}:ButtonHTMLAttributes<HTMLButtonElement>&{variant?:"dark"|"outline"|"light";small?:boolean}){
  return <button type="button" className={["button",variant,small?"small":"",className].join(" ")} {...props}/>;
}
export function ActionLink({href,children,dark=false}:{href:string;children:ReactNode;dark?:boolean}){
  return <a className={"button "+(dark?"dark":"outline")} href={href}>{children}<ArrowUpRight size={15} aria-hidden/></a>;
}
export function SectionHead({index,title,description}:{index:string;title:string;description:string}){
  return <div className="section-head" data-reveal><div><div className="overline">{index}</div><h2>{title}<span className="accent">.</span></h2></div><p>{description}</p></div>;
}
export function CopyButton({value,label,light=false}:{value:string;label?:string;light?:boolean}){
  const {t}=useLocale();
  const [result,setResult]=useState<{value:string;status:"success"|"error"}|null>(null);
  const status=result?.value===value?result.status:"idle";
  useEffect(()=>{if(!result)return;const timer=setTimeout(()=>setResult(null),2500);return ()=>clearTimeout(timer)},[result]);
  async function copy(){
    try{
      if(navigator.clipboard&&window.isSecureContext)await navigator.clipboard.writeText(value);
      else{const input=document.createElement("textarea");input.value=value;input.style.position="fixed";input.style.opacity="0";document.body.append(input);input.select();const ok=document.execCommand("copy");input.remove();if(!ok)throw Error("Copy unavailable");}
      setResult({value,status:"success"});
    }catch{setResult({value,status:"error"})}
  }
  return <div className="copy-wrap"><Button variant={light?"light":"outline"} small onClick={copy}>{status==="success"?t("Copied","Tersalin"):label||t("Copy","Salin")}{status==="success"?<Check size={15}/>:<Copy size={15}/>}</Button><span role="status" className="copy-status">{status==="error"?t("Copy unavailable. Select the text manually.","Tidak dapat menyalin. Pilih teks secara manual."):status==="success"?t("Copied to clipboard.","Disalin ke clipboard."):""}</span></div>;
}
