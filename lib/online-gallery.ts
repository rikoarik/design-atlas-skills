export type OnlineEntry={
 id:string;title:string;kind:"design"|"motion";group:string;provider:string;url:string;focus:string;
 preview:string|null;evidence:"thumbnail-reviewed"|"page-metadata";style_tags:string[];technologies:string[];
};
export type OnlineFilters={query:string;kind:string;provider:string;group:string;tech:string;style:string};
export function filterOnline(entries:OnlineEntry[],f:OnlineFilters){
 const terms=f.query.toLowerCase().trim().split(/\s+/).filter(Boolean);
 return entries.filter(r=>
  (!f.kind||r.kind===f.kind)&&(!f.provider||r.provider===f.provider)&&(!f.group||r.group===f.group)&&
  (!f.tech||r.technologies.includes(f.tech))&&(!f.style||r.style_tags.includes(f.style))&&
  terms.every(q=>[r.id,r.title,r.provider,r.group,r.focus,...r.technologies,...r.style_tags].join(" ").toLowerCase().includes(q)));
}
export function validateOnline(entries:OnlineEntry[]){
 const ids=new Set<string>(),urls=new Set<string>();
 for(const e of entries){
  if(!/^(web|ui|brand|mot)-[a-z0-9-]+$/.test(e.id)||ids.has(e.id)||urls.has(e.url)||!["design","motion"].includes(e.kind)||!["thumbnail-reviewed","page-metadata"].includes(e.evidence))throw Error("Invalid online entry: "+e.id);
  const u=new URL(e.url);if(u.protocol!=="https:"||u.username||u.password)throw Error("Unsafe reference URL: "+e.id);
  if(e.preview){const img=new URL(e.preview);if(img.protocol!=="https:"||img.hostname!=="cdn.lapa.ninja"||img.username||img.password)throw Error("Unexpected thumbnail source: "+e.id)}
  if(e.evidence==="thumbnail-reviewed"&&!e.preview)throw Error("Missing reviewed thumbnail: "+e.id);
  ids.add(e.id);urls.add(e.url);
 }
 return entries;
}
