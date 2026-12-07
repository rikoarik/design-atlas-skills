"use client";
import { useEffect,useMemo,useRef,useState } from "react";
import Image from "next/image";
import { ArrowDown,ArrowUpRight,Check,Heart,Plus,Search,X } from "lucide-react";
import { categories,filterReferences,humanize,type Profile,type Reference } from "@/lib/atlas";
import { useAtlasStore } from "@/lib/store";
import { Button,SectionHead } from "./ui";

function ReferenceCard({r,onOpen,saved,selected,toggleSaved,toggleSelected}:{r:Reference;onOpen:()=>void;saved:boolean;selected:boolean;toggleSaved:()=>void;toggleSelected:()=>void}){
  return <article className="ref-card">
    <button type="button" className="ref-media" onClick={onOpen} aria-label={"View "+r.title}>
      <Image src={r.thumb} alt={r.title} width={r.width} height={r.height} sizes="(max-width:760px) 45vw, (max-width:1100px) 30vw, 23vw" loading="lazy"/>
    </button>
    <div className="ref-info"><div className="ref-copy"><button className="ref-title" type="button" onClick={onOpen}>{r.title}</button><div className="ref-caption">{r.id.toUpperCase()} · {categories[r.category]||humanize(r.category)}</div></div>
      <div className="ref-buttons"><button type="button" className="icon-button" aria-pressed={saved} aria-label={(saved?"Remove ":"Save ")+r.title} onClick={toggleSaved}><Heart size={17} fill={saved?"currentColor":"none"}/></button><button type="button" className="icon-button" aria-pressed={selected} aria-label={(selected?"Remove from prompt ":"Add to prompt ")+r.title} onClick={toggleSelected}>{selected?<Check size={17}/>:<Plus size={17}/>}</button></div>
    </div>
  </article>;
}
function ReferenceDialog({r,onClose}:{r:Reference|null;onClose:()=>void}){
  const dialog=useRef<HTMLDialogElement>(null);
  const selected=useAtlasStore(s=>s.selected);
  const toggle=useAtlasStore(s=>s.toggleSelected);
  useEffect(()=>{
    const el=dialog.current;if(!el)return;
    if(r&&!el.open)el.showModal();
    if(!r&&el.open)el.close();
  },[r]);
  return <dialog className="detail" aria-labelledby="detail-title" ref={dialog} onClose={onClose} onClick={e=>{if(e.target===e.currentTarget)dialog.current?.close()}} data-lenis-prevent>
    {r&&<><div className="detail-top"><span className="overline">{r.id.toUpperCase()} / {categories[r.category]||humanize(r.category)}</span><button type="button" className="icon-button" aria-label="Close reference" onClick={()=>dialog.current?.close()}><X size={20}/></button></div>
      <Image src={r.image} alt={r.title} width={r.width} height={r.height} sizes="90vw"/>
      <div className="detail-body"><div><h2 id="detail-title">{r.title}</h2><div className="tags">{r.styles.map(s=><span key={s}>{humanize(s)}</span>)}</div><h3>Visual observations</h3><ul>{r.observations.map((o,i)=><li key={i}>{o}</li>)}</ul><h3>Transferable principle</h3><p>{r.principle||"Inspect before adapting."}</p><h3>Limitations & rights</h3><p>{r.limitations.join(" ")} Reuse rights: {r.license}.</p></div><div className="detail-actions"><Button variant="dark" onClick={()=>toggle(r.id)}>{selected.includes(r.id)?"Remove from prompt":"Add to prompt"}{selected.includes(r.id)?<Check size={16}/>:<Plus size={16}/>}</Button>{r.source&&<a className="button outline" href={r.source} target="_blank" rel="noreferrer">Source <ArrowUpRight size={15}/></a>}</div></div></>}
  </dialog>;
}
export function Gallery({refs,styles}:{refs:Reference[];styles:Profile[]}){
  const [query,setQuery]=useState(""),[category,setCategory]=useState(""),[style,setStyle]=useState(""),[savedOnly,setSavedOnly]=useState(false),[shown,setShown]=useState(24),[detail,setDetail]=useState<Reference|null>(null);
  const saved=useAtlasStore(s=>s.saved),selected=useAtlasStore(s=>s.selected),toggleSaved=useAtlasStore(s=>s.toggleSaved),toggleSelected=useAtlasStore(s=>s.toggleSelected);
  const cats=useMemo(()=>[...new Set(refs.map(r=>r.category))].sort(),[refs]);
  const results=useMemo(()=>filterReferences(refs,{query,category,style,savedOnly},saved),[refs,query,category,style,savedOnly,saved]);
  const count=(xs:string[])=>refs.filter(r=>xs.includes(r.id)).length;
  return <section id="explore" className="section shell">
    <SectionHead index="01 / VISUAL LIBRARY" title="Find your direction" description="From a minimal dashboard to an expressive poster. Browse actual references and build a shortlist for your next brief."/>
    <div className="gallery-tools">
      <label className="search-field"><Search size={20} aria-hidden/><input type="search" placeholder="Search projects, styles, details…" aria-label="Search references" value={query} onChange={e=>{setQuery(e.target.value);setShown(24)}}/></label>
      <label className="filter"><span>Category</span><select aria-label="Category" value={category} onChange={e=>{setCategory(e.target.value);setShown(24)}}><option value="">All categories</option>{cats.map(c=><option key={c} value={c}>{categories[c]||humanize(c)}</option>)}</select></label>
      <label className="filter"><span>Style</span><select aria-label="Style" value={style} onChange={e=>{setStyle(e.target.value);setShown(24)}}><option value="">All styles</option>{styles.map(s=><option key={s.id} value={s.id}>{s.label}</option>)}</select></label>
      <Button small aria-pressed={savedOnly} onClick={()=>{setSavedOnly(v=>!v);setShown(24)}}><Heart size={16}/> Saved {count(saved)}</Button>
      <button type="button" className="text-button" onClick={()=>{setQuery("");setCategory("");setStyle("");setSavedOnly(false);setShown(24)}}>Reset</button>
    </div>
    <div className="gallery-meta"><p role="status">Showing {Math.min(shown,results.length)} of {results.length} references</p><a className="text-button" href="#prompts">Use selected in prompt ({count(selected)}) <ArrowUpRight size={14}/></a></div>
    {results.length?<div className="gallery-grid" aria-label="Visual references">{results.slice(0,shown).map(r=><ReferenceCard key={r.id} r={r} onOpen={()=>setDetail(r)} saved={saved.includes(r.id)} selected={selected.includes(r.id)} toggleSaved={()=>toggleSaved(r.id)} toggleSelected={()=>toggleSelected(r.id)}/>)}</div>:<div className="empty"><h3>No matching references.</h3><p>Try another keyword or reset the filters.</p></div>}
    <div className="gallery-bottom">{shown<results.length&&<Button onClick={()=>setShown(n=>n+24)}>Load more references <ArrowDown size={16}/></Button>}<a href="/atlas/gallery.html" className="text-button">Open original offline index <ArrowUpRight size={14}/></a></div>
    <p className="fineprint">Reference imagery is third-party material. Attribution and reuse rights are not fully verified. Use it for visual study, not as production artwork.</p>
    <ReferenceDialog r={detail} onClose={()=>setDetail(null)}/>
  </section>;
}
