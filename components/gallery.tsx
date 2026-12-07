"use client";
import { useEffect,useMemo,useRef,useState } from "react";
import Image from "next/image";
import { ArrowDown,ArrowUpRight,Check,Heart,Plus,Search,X } from "lucide-react";
import { categories,filterReferences,humanize,type Profile,type Reference } from "@/lib/atlas";
import { useAtlasStore } from "@/lib/store";
import {categoryLabel,styleLabels} from "@/lib/i18n";
import {useLocale} from "./use-locale";
import {CustomSelect} from "./custom-select";

import { Button,SectionHead } from "./ui";

function ReferenceCard({r,onOpen,saved,selected,toggleSaved,toggleSelected}:{r:Reference;onOpen:()=>void;saved:boolean;selected:boolean;toggleSaved:()=>void;toggleSelected:()=>void}){
  const {locale,t}=useLocale();
  return <article className="ref-card">
    <button type="button" className="ref-media" onClick={onOpen} aria-label={t("View ","Lihat ")+r.title}>
      <Image src={r.thumb} alt={r.title} width={r.width} height={r.height} sizes="(max-width:760px) 45vw, (max-width:1100px) 30vw, 23vw" loading="lazy"/>
    </button>
    <div className="ref-info"><div className="ref-copy"><button className="ref-title" type="button" onClick={onOpen}>{r.title}</button><div className="ref-caption">{r.id.toUpperCase()} · {categoryLabel(r.category,categories[r.category]||humanize(r.category),locale)}</div></div>
      <div className="ref-buttons"><button type="button" className="icon-button" aria-pressed={saved} aria-label={(saved?t("Remove ","Hapus favorit "):t("Save ","Simpan "))+r.title} onClick={toggleSaved}><Heart size={17} fill={saved?"currentColor":"none"}/></button><button type="button" className="icon-button" aria-pressed={selected} aria-label={(selected?t("Remove from prompt ","Hapus dari prompt "):t("Add to prompt ","Tambahkan ke prompt "))+r.title} onClick={toggleSelected}>{selected?<Check size={17}/>:<Plus size={17}/>}</button></div>
    </div>
  </article>;
}
function ReferenceDialog({r,onClose}:{r:Reference|null;onClose:()=>void}){
  const {locale,t}=useLocale();
  const dialog=useRef<HTMLDialogElement>(null);
  const selected=useAtlasStore(s=>s.selected);
  const toggle=useAtlasStore(s=>s.toggleSelected);
  useEffect(()=>{
    const el=dialog.current;if(!el)return;
    if(r&&!el.open)el.showModal();
    if(!r&&el.open)el.close();
  },[r]);
  return <dialog className="detail" aria-labelledby="detail-title" ref={dialog} onClose={onClose} onClick={e=>{if(e.target===e.currentTarget)dialog.current?.close()}} data-lenis-prevent>
    {r&&<><div className="detail-top"><span className="overline">{r.id.toUpperCase()} / {categoryLabel(r.category,categories[r.category]||humanize(r.category),locale)}</span><button type="button" className="icon-button" aria-label={t("Close reference","Tutup referensi")} onClick={()=>dialog.current?.close()}><X size={20}/></button></div>
      <Image src={r.image} alt={r.title} width={r.width} height={r.height} sizes="90vw"/>
      <div className="detail-body"><div><h2 id="detail-title">{r.title}</h2><div className="tags">{styleLabels(r.styles.map(s=>({id:s,label:humanize(s)})),locale).map(s=><span key={s.id}>{s.label}</span>)}</div><h3>{t("Visual observations","Pengamatan visual")}</h3>{locale==="en"&&<p className="micro">Original catalog notes in Indonesian.</p>}<ul>{r.observations.map((o,i)=><li key={i}>{o}</li>)}</ul><h3>{t("Transferable principle","Prinsip adaptasi")}</h3><p>{r.principle||t("Inspect before adapting.","Amati sebelum mengadaptasi.")}</p><h3>{t("Limitations & rights","Batasan dan hak penggunaan")}</h3><p>{r.limitations.join(" ")} {t("Reuse rights:","Hak penggunaan:")} {r.license==="unknown"?t("unknown","belum diketahui"):r.license}.</p></div><div className="detail-actions"><Button variant="dark" onClick={()=>toggle(r.id)}>{selected.includes(r.id)?t("Remove from prompt","Hapus dari prompt"):t("Add to prompt","Tambahkan ke prompt")}{selected.includes(r.id)?<Check size={16}/>:<Plus size={16}/>}</Button>{r.source&&<a className="button outline" href={r.source} target="_blank" rel="noreferrer">{t("Source","Sumber")} <ArrowUpRight size={15}/></a>}</div></div></>}
  </dialog>;
}
export function Gallery({refs,styles}:{refs:Reference[];styles:Profile[]}){
  const {locale,t}=useLocale();
  const [query,setQuery]=useState(""),[category,setCategory]=useState(""),[style,setStyle]=useState(""),[savedOnly,setSavedOnly]=useState(false),[shown,setShown]=useState(24),[detail,setDetail]=useState<Reference|null>(null);
  const saved=useAtlasStore(s=>s.saved),selected=useAtlasStore(s=>s.selected),toggleSaved=useAtlasStore(s=>s.toggleSaved),toggleSelected=useAtlasStore(s=>s.toggleSelected);
  const cats=useMemo(()=>[...new Set(refs.map(r=>r.category))].sort(),[refs]);
  const results=useMemo(()=>filterReferences(refs,{query,category,style,savedOnly},saved,r=>[categoryLabel(r.category,categories[r.category]||humanize(r.category),"id"),...styleLabels(r.styles.map(s=>({id:s,label:humanize(s)})),"id").map(s=>s.label)]),[refs,query,category,style,savedOnly,saved]);
  const count=(xs:string[])=>refs.filter(r=>xs.includes(r.id)).length;
  return <section id="explore" className="section shell">
    <SectionHead index={t("01 / VISUAL LIBRARY","01 / PERPUSTAKAAN VISUAL")} title={t("Find your direction","Temukan arah desain")} description={t("From a minimal dashboard to an expressive poster. Browse actual references and build a shortlist for your next brief.","Dari dasbor minimalis hingga poster ekspresif. Jelajahi referensi nyata dan susun shortlist untuk brief berikutnya.")}/>
    <div className="gallery-tools">
      <label className="search-field"><Search size={20} aria-hidden/><input type="search" placeholder={t("Search projects, styles, details…","Cari proyek, gaya, detail…")} aria-label={t("Search references","Cari referensi")} value={query} onChange={e=>{setQuery(e.target.value);setShown(24)}}/></label>
      <div className="filter"><span>{t("Category","Kategori")}</span><CustomSelect compact label={t("Category","Kategori")} value={category} onChange={v=>{setCategory(v);setShown(24)}} options={[{value:"",label:t("All categories","Semua kategori")},...cats.map(c=>({value:c,label:categoryLabel(c,categories[c]||humanize(c),locale)}))]}/></div>
      <div className="filter"><span>{t("Style","Gaya")}</span><CustomSelect compact label={t("Style","Gaya")} value={style} onChange={v=>{setStyle(v);setShown(24)}} options={[{value:"",label:t("All styles","Semua gaya")},...styleLabels(styles,locale).map(s=>({value:s.id,label:s.label}))]}/></div>
      <Button small aria-pressed={savedOnly} onClick={()=>{setSavedOnly(v=>!v);setShown(24)}}><Heart size={16}/> {t("Saved","Favorit")} {count(saved)}</Button>
      <button type="button" className="text-button" onClick={()=>{setQuery("");setCategory("");setStyle("");setSavedOnly(false);setShown(24)}}>Reset</button>
    </div>
    <div className="gallery-meta"><p role="status">{t("Showing","Menampilkan")} {Math.min(shown,results.length)} {t("of","dari")} {results.length} {t("references","referensi")}</p><a className="text-button" href="#prompts">{t("Use selected in prompt","Gunakan pilihan dalam prompt")} ({count(selected)}) <ArrowUpRight size={14}/></a></div>
    {results.length?<div className="gallery-grid" aria-label={t("Visual references","Referensi visual")}>{results.slice(0,shown).map(r=><ReferenceCard key={r.id} r={r} onOpen={()=>setDetail(r)} saved={saved.includes(r.id)} selected={selected.includes(r.id)} toggleSaved={()=>toggleSaved(r.id)} toggleSelected={()=>toggleSelected(r.id)}/>)}</div>:<div className="empty"><h3>{t("No matching references.","Tidak ada referensi yang cocok.")}</h3><p>{t("Try another keyword or reset the filters.","Coba kata kunci lain atau reset filter.")}</p></div>}
    <div className="gallery-bottom">{shown<results.length&&<Button onClick={()=>setShown(n=>n+24)}>{t("Load more references","Muat referensi lainnya")} <ArrowDown size={16}/></Button>}<a href="/atlas/gallery.html" className="text-button">{t("Open original offline index","Buka indeks offline asli")} <ArrowUpRight size={14}/></a></div>
    <p className="fineprint">{t("Reference imagery is third-party material. Attribution and reuse rights are not fully verified. Use it for visual study, not as production artwork.","Gambar referensi berasal dari pihak ketiga. Atribusi dan hak penggunaan belum sepenuhnya terverifikasi. Gunakan untuk studi visual, bukan aset produksi.")}</p>
    <ReferenceDialog r={detail} onClose={()=>setDetail(null)}/>
  </section>;
}
