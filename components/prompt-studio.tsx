"use client";
import { useEffect,useMemo,useState } from "react";
import { Download,X } from "lucide-react";
import { makePrompt,presets,type Profile,type Reference,type PromptOptions } from "@/lib/atlas";
import { useAtlasStore } from "@/lib/store";
import {localizeBrief,localizePreset,projectLabels,styleLabels} from "@/lib/i18n";
import {useLocale} from "./use-locale";
import {CustomSelect} from "./custom-select";
import type {OnlineEntry} from "@/lib/online-gallery";

import { CopyButton,SectionHead } from "./ui";
const initial:PromptOptions={project:presets[0].project,style:presets[0].style,deliverable:presets[0].deliverable,motion:presets[0].motion,brief:presets[0].brief,language:"en",icons:"auto",anti:true,reuse:true,external:true};
export function PromptStudio({refs,projects,styles,online}:{refs:Reference[];projects:Profile[];styles:Profile[];online:OnlineEntry[]}){
  const {locale,t}=useLocale();
  const [options,setOptions]=useState<PromptOptions>(()=>({...initial,language:locale,brief:localizePreset(presets[0],locale).brief})),[preset,setPreset]=useState(0);
  const [draftReady,setDraftReady]=useState(false);
  // Retain an active brief during full-page navigation between language routes.
  useEffect(()=>{
    try{
      const raw=sessionStorage.getItem("dexotic-atlas-prompt-v1");
      if(raw){
        const d=JSON.parse(raw) as Partial<PromptOptions>;
        if(projects.some(p=>p.id===d.project)&&(d.style===""||styles.some(s=>s.id===d.style))
          &&["code","figma","direction","audit","motion"].includes(d.deliverable||"")
          &&["auto","restrained","expressive","none"].includes(d.motion||"")
          &&(d.language==="id"||d.language==="en")&&typeof d.brief==="string"
          &&["auto","none","Lucide","Phosphor","Tabler","Material Symbols"].includes(d.icons||"")
          &&typeof d.anti==="boolean"&&typeof d.reuse==="boolean"&&typeof d.external==="boolean"){
          setOptions(d as PromptOptions);setPreset(-1);
        }
      }
    }catch{/* Browser storage may be unavailable. */}
    setDraftReady(true);
  },[projects,styles]);
  useEffect(()=>{if(draftReady)try{sessionStorage.setItem("dexotic-atlas-prompt-v1",JSON.stringify(options))}catch{/* Optional local persistence. */}},[options,draftReady]);
  const selectedIds=useAtlasStore(s=>s.selected),toggle=useAtlasStore(s=>s.toggleSelected),clear=useAtlasStore(s=>s.clearSelected);
  const selected=useMemo(()=>[...refs.filter(r=>selectedIds.includes(r.id)),...online.filter(r=>selectedIds.includes(r.id)).map(r=>({id:r.id,title:r.title,source:r.url,evidence:r.evidence}))],[refs,online,selectedIds]);
  const prompt=useMemo(()=>makePrompt(options,projectLabels(projects,options.language),styleLabels(styles,options.language),selected),[options,projects,styles,selected]);
  function change<K extends keyof PromptOptions>(key:K,value:PromptOptions[K]){setOptions(s=>({...s,[key]:value,...(key==="language"?{brief:localizeBrief(s.brief,presets,value as PromptOptions["language"])}:{})}));setPreset(-1)}
  function download(){const u=URL.createObjectURL(new Blob([prompt],{type:"text/plain;charset=utf-8"}));const a=document.createElement("a");a.href=u;a.download="dexotic-design-prompt.txt";a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
  return <section id="prompts" className="section studio"><div className="shell">
    <SectionHead index="02 / PROMPT STUDIO" title={t("Start with a brief","Mulai dari brief")} description={t("Choose a starting point, customize medium and style, and copy a ready-to-use instruction for your agent.","Pilih template, sesuaikan media dan gaya, lalu salin instruksi siap pakai untuk AI pilihanmu.")}/>
    <div className="preset-grid" aria-label={t("Prompt templates","Template prompt")}>{presets.map((p,i)=><button type="button" className="preset" key={p.title} aria-pressed={preset===i} onClick={()=>{setPreset(i);setOptions(s=>{const {project,style,deliverable,motion,brief}=localizePreset(p,s.language);return {...s,project,style,deliverable,motion,brief}})}}><span className="num">{String(i+1).padStart(2,"0")}</span><strong>{localizePreset(p,locale).title}</strong><span>{localizePreset(p,locale).desc}</span></button>)}</div>
    <div className="builder"><form className="builder-form" onSubmit={e=>e.preventDefault()}><div className="builder-title"><span className="step-index">A.</span><h3>{t("Define the project","Tentukan proyek")}</h3></div>
      <div className="fields">
        <div className="select-field"><span>{t("Project type","Jenis proyek")}</span><CustomSelect label={t("Project type","Jenis proyek")} value={options.project} onChange={v=>change("project",v)} options={projectLabels(projects,locale).map(p=>({value:p.id,label:p.label}))}/></div>
        <div className="select-field"><span>{t("Visual style","Gaya visual")}</span><CustomSelect label={t("Visual style","Gaya visual")} value={options.style} onChange={v=>change("style",v)} options={[{value:"",label:t("Let Atlas recommend","Rekomendasi Atlas")},...styleLabels(styles,locale).map(p=>({value:p.id,label:p.label}))]}/></div>
        <div className="select-field"><span>{t("Deliverable","Output")}</span><CustomSelect label={t("Deliverable","Output")} value={options.deliverable} onChange={v=>change("deliverable",v as PromptOptions["deliverable"])} options={[{value:"code",label:t("Implement in code","Implementasi kode")},{value:"figma",label:t("Editable Figma design","Desain Figma editable")},{value:"direction",label:t("Art direction / moodboard","Art direction / moodboard")},{value:"audit",label:t("Design review / redesign","Audit / redesign UI")},{value:"motion",label:t("Motion / storyboard","Motion / storyboard")}]}/></div>
        <div className="select-field"><span>{t("Motion","Motion")}</span><CustomSelect label={t("Motion","Motion")} value={options.motion} onChange={v=>change("motion",v as PromptOptions["motion"])} options={[{value:"auto",label:t("Purposeful, recommend","Rekomendasi sesuai fungsi")},{value:"restrained",label:t("Subtle / microinteractions","Halus / microinteraction")},{value:"expressive",label:t("Expressive / scroll & cinematic","Ekspresif / scroll & sinematik")},{value:"none",label:t("Static / no motion","Statis / tanpa motion")}]}/></div>
        <div className="select-field"><span>{t("Prompt language","Bahasa prompt")}</span><CustomSelect label={t("Prompt language","Bahasa prompt")} value={options.language} onChange={v=>change("language",v as PromptOptions["language"])} options={[{value:"id",label:"Bahasa Indonesia"},{value:"en",label:"English"}]}/></div>
        <div className="select-field"><span>{t("Icon direction","Pilihan ikon")}</span><CustomSelect label={t("Icon direction","Pilihan ikon")} value={options.icons} onChange={v=>change("icons",v)} options={[{value:"auto",label:t("Match the project","Sesuaikan proyek")},...["Lucide","Phosphor","Tabler","Material Symbols"].map(i=>({value:i,label:i})),{value:"none",label:t("No icon family required","Tidak memerlukan ikon")}]}/></div>
      </div>
      <label>{t("What are you building?","Apa yang ingin kamu buat?")}<textarea rows={4} value={options.brief} onChange={e=>change("brief",e.target.value)} placeholder={t("Describe your audience, product, content and desired result…","Jelaskan audiens, produk, konten dan hasil yang diinginkan…")}/></label>
      <fieldset className="checks"><legend>{t("Quality requirements","Standar kualitas")}</legend>{([["anti",t("Anti-slop visual review","Review visual anti-slop")],["reuse",t("Reusable components / tokens","Komponen reusable / token")],["external",t("Research external references","Riset referensi eksternal")]] as const).map(([key,label])=><label key={key}><input type="checkbox" checked={options[key]} onChange={e=>change(key,e.target.checked)}/> {label}</label>)}</fieldset>
      <div className="selection-info"><span>{t("Reference shortlist","Shortlist referensi")} {selected.length>0&&<button className="text-button clear-selection" type="button" onClick={clear}>{t("Clear","Kosongkan")}</button>}</span><div className="selection-chips">{selected.length?selected.map(r=><button type="button" className="selection-chip" title={r.title} key={r.id} onClick={()=>toggle(r.id)} aria-label={t("Remove ","Hapus ")+r.id}>{r.id} <X size={12}/></button>):<span className="muted">{t("No references selected. Add from the gallery.","Belum ada referensi pilihan. Tambahkan dari galeri.")}</span>}</div></div>
    </form><div className="prompt-output"><div className="output-head"><div><span className="step-index">B.</span><h3>{t("Your prompt","Prompt kamu")}</h3></div><CopyButton value={prompt} label={t("Copy prompt","Salin prompt")} light/></div><textarea aria-label={t("Generated design prompt","Hasil prompt desain")} readOnly spellCheck={false} value={prompt}/><div className="output-foot"><span>{t("Ready for any compatible agent.","Siap digunakan di AI yang kompatibel.")}</span><button type="button" className="text-button" onClick={download}>{t("Download .txt","Unduh .txt")} <Download size={14}/></button></div></div></div>
  </div></section>;
}
