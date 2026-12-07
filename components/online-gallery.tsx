"use client";
import {useMemo,useState} from "react";
import {ArrowUpRight,Check,Plus,Search,Film,Image as ImageIcon} from "lucide-react";
import {filterOnline,type OnlineEntry,type OnlineFilters} from "@/lib/online-gallery";
import {useAtlasStore} from "@/lib/store";
import {useLocale} from "./use-locale";
import {SectionHead,ActionLink} from "./ui";
import {CustomSelect} from "./custom-select";
const initial:OnlineFilters={query:"",kind:"",provider:"",group:"",tech:"",style:""};
const groups:Record<string,string>={"landing-saas":"Landing / SaaS",portfolio:"Portfolio",commerce:"Commerce",dashboard:"Dashboard",mobile:"Mobile",branding:"Branding","3d":"3D",interaction:"Interaction",gallery:"Gallery",scroll:"Scroll",text:"Text",layout:"Layout",feedback:"Feedback",transition:"Transition",svg:"SVG",library:"Library"};
const groupID:Record<string,string>={portfolio:"Portofolio",commerce:"E-commerce",dashboard:"Dashboard",mobile:"Mobile",branding:"Branding",interaction:"Interaksi",gallery:"Galeri",scroll:"Scroll",text:"Teks",layout:"Tata letak",feedback:"Umpan balik",transition:"Transisi",library:"Pustaka"};
function ExternalPreview({entry}:{entry:OnlineEntry}){
 const [failed,setFailed]=useState(false);
 const {t}=useLocale();
 if(!entry.preview||failed)return null;
 return <a href={entry.url} target="_blank" rel="noreferrer" className="online-preview"><img src={entry.preview} alt={t("Source thumbnail: ","Thumbnail sumber: ")+entry.title} loading="lazy" decoding="async" referrerPolicy="no-referrer" onError={()=>setFailed(true)}/></a>;
}
function EntryCard({entry}:{entry:OnlineEntry}){
 const {t,locale}=useLocale();const chosen=useAtlasStore(s=>s.selected.includes(entry.id)),toggle=useAtlasStore(s=>s.toggleSelected);
 return <article className="online-card">
 <ExternalPreview entry={entry}/>
 <div className="online-card-body"><div className="online-card-meta"><span>{entry.kind==="motion"?<Film size={14} aria-hidden/>:<ImageIcon size={14} aria-hidden/>}{entry.provider}</span><span>{locale==="id"?groupID[entry.group]||groups[entry.group]||entry.group:groups[entry.group]||entry.group}</span></div>
 <h3><a href={entry.url} target="_blank" rel="noreferrer">{entry.title} <ArrowUpRight size={15} aria-hidden/></a></h3>
 <p className="online-focus" lang="id">{locale==="en"&&<small>Original notes (ID): </small>}{entry.focus}</p>
 <div className="online-tags">{[...entry.technologies,...entry.style_tags].slice(0,6).map(tag=><span key={tag}>{tag}</span>)}</div>
 <div className="online-card-foot"><span className="micro">{entry.evidence==="thumbnail-reviewed"?t("Thumbnail reviewed","Thumbnail ditinjau"):t("Source metadata · inspect first","Metadata sumber · inspeksi dulu")}</span><button className="online-add" type="button" aria-pressed={chosen} aria-label={(chosen?t("Remove ","Hapus "):t("Select ","Pilih "))+entry.title} onClick={()=>toggle(entry.id)}>{chosen?<Check size={17}/>:<Plus size={17}/>}</button></div>
 </div></article>
}
export function OnlineGallery({entries}:{entries:OnlineEntry[]}){
 const {locale,t}=useLocale();const [filters,setFilters]=useState(initial),[limit,setLimit]=useState(12);
 const filtered=useMemo(()=>filterOnline(entries,filters),[entries,filters]);
 const designCount=entries.filter(e=>e.kind==="design").length,motionCount=entries.filter(e=>e.kind==="motion").length;
 const selected=useAtlasStore(s=>s.selected);
 const count=entries.filter(e=>selected.includes(e.id)).length;
 function change<K extends keyof OnlineFilters>(key:K,value:OnlineFilters[K]){setFilters(prev=>({...prev,[key]:value}));setLimit(12)}
 const options=(values:string[],label:string,format=(x:string)=>x)=>[{value:"",label},...[...new Set(values)].sort().map(value=>({value,label:format(value)}))];
 return <section id="online" className="section shell">
 <SectionHead index={t("EXTENDED / ONLINE INDEX","EKSTENSI / INDEKS ONLINE")} title={t("Explore beyond the atlas.","Eksplorasi lebih luas.")} description={t("Browse external design work and motion techniques. Open the source to inspect actual behavior before adapting it.","Jelajahi karya desain dan teknik motion eksternal. Buka sumber untuk memeriksa karya dan gerak aktual sebelum mengadaptasi.")}/>
 <div className="online-toolbar"><div className="online-tabs" role="group" aria-label={t("Reference type","Jenis referensi")}>{[["",t("All","Semua"),entries.length],["design",t("Design","Desain"),designCount],["motion","Motion",motionCount]].map(([value,label,n])=><button type="button" key={String(value)} aria-pressed={filters.kind===value} onClick={()=>change("kind",String(value))}>{label} <small>{n}</small></button>)}</div><a href="#prompts" className="online-shortlist">{t("Selected","Terpilih")} ({count}) <ArrowUpRight size={16}/></a></div>
 <div className="online-filters"><label className="online-search"><Search size={18} aria-hidden/><input type="search" aria-label={t("Search online references","Cari referensi online")} placeholder={t("Search work or technique...","Cari karya atau teknik...")} value={filters.query} onChange={e=>change("query",e.target.value)}/></label>
 <CustomSelect label={t("Source","Sumber")} value={filters.provider} options={options(entries.map(e=>e.provider),t("All sources","Semua sumber"))} onChange={v=>change("provider",v)}/>
 <CustomSelect label={t("Category","Kategori")} value={filters.group} options={options(entries.map(e=>e.group),t("All categories","Semua kategori"),x=>locale==="id"?groupID[x]||groups[x]||x:groups[x]||x)} onChange={v=>change("group",v)}/>
 <CustomSelect label={t("Technology","Teknologi")} value={filters.tech} options={options(entries.flatMap(e=>e.technologies),t("All technologies","Semua teknologi"))} onChange={v=>change("tech",v)}/>
 <CustomSelect label={t("Style","Gaya")} value={filters.style} options={options(entries.flatMap(e=>e.style_tags),t("All styles","Semua gaya"))} onChange={v=>change("style",v)}/>
 </div>
 <div className="online-result"><span role="status">{filtered.length} {t("references","referensi")}</span><button type="button" className="text-button" onClick={()=>{setFilters(initial);setLimit(12)}}>{t("Reset filters","Reset filter")}</button></div>
 {filtered.length?<div className="online-grid">{filtered.slice(0,limit).map(entry=><EntryCard key={entry.id} entry={entry}/>)}</div>:<p className="online-empty">{t("No matching references. Try another filter.","Tidak ada referensi yang cocok. Coba filter lain.")}</p>}
 {limit<filtered.length&&<div className="online-more"><button type="button" className="online-load" onClick={()=>setLimit(n=>n+12)}>{t("Load more","Muat lainnya")} ({Math.min(12,filtered.length-limit)})</button></div>}
 <p className="micro online-note">{t("External links and observed thumbnails are not verified live-motion recordings. Respect source licenses. Inspect each source before using it.","Tautan eksternal dan thumbnail bukan rekaman motion terverifikasi. Hormati lisensi sumber dan periksa karya sebelum digunakan.")}</p>
 <ActionLink href="/atlas/online-gallery.html">{t("Open portable online index","Buka indeks online portabel")}</ActionLink>
 </section>
}
