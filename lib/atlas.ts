export type Profile = { id: string; label: string };
export type Reference = {
  id: string; title: string; category: string; styles: string[]; tags: string[];
  image: string; thumb: string; width: number; height: number;
  source: string | null; observations: string[]; principle: string; limitations: string[]; license: string;
};
export type RawReference = {
  id: string; title: string; category_slug: string; local_path: string; width: number; height: number;
  style_tags?: string[]; tags?: string[]; original_source_url?: string | null; pinterest_url?: string | null;
  license_status?: string; visual_review?: { observations?: string[]; transfer_principle?: string; limitations?: string[] };
};
export const categories: Record<string,string> = {
  "web-landing-portfolio":"Web / landing / portfolio","dashboard-saas":"Dashboard / SaaS",
  "mobile-app-flows":"Mobile app flows","mobile-ecommerce":"Mobile commerce","mobile-fintech-utility":"Mobile fintech / utility",
  "web-ecommerce":"Web commerce","branding-identity":"Brand identity","typography-posters":"Typography / posters",
  "design-system-components":"Design systems","data-visualization-infographic":"Data visualization","editorial-layout":"Editorial layouts",
  "illustration-icons":"Illustration / icons","packaging":"Packaging","motion-kinetic-typography":"Motion / kinetic type",
  "3d-cgi-art-direction":"3D / CGI","industrial-product-design":"Industrial design","interior-retail-exhibition":"Interior / retail",
  "architecture-landscape":"Architecture","fashion-textile-pattern":"Fashion / textiles","social-campaign":"Social campaigns"
};
export function humanize(value:string) { return value.replace(/-/g," ").replace(/\b\w/g,c=>c.toUpperCase()); }
export function safeURL(value?:string|null) {
  try { const u = new URL(value || ""); return ["http:","https:"].includes(u.protocol) ? u.href : null; } catch { return null; }
}
export function normalizeReference(r:RawReference):Reference {
  if(!/^[a-z0-9-]+$/.test(r.id) || !/^assets\/images\/[\w.-]+\.(?:jpg|jpeg|png|webp|gif)$/i.test(r.local_path)
    || !Number.isFinite(r.width) || !Number.isFinite(r.height) || r.width<1 || r.height<1) throw Error("Invalid catalog reference: "+r.id);
  return { id:r.id,title:r.title,category:r.category_slug,styles:r.style_tags||[],tags:r.tags||[],
    image:"/atlas/"+r.local_path.replace(/^assets\//,""),thumb:"/atlas/thumbs/"+r.id+".webp",
    width:r.width,height:r.height,source:safeURL(r.original_source_url)||safeURL(r.pinterest_url),
    observations:r.visual_review?.observations||[],principle:r.visual_review?.transfer_principle||"",
    limitations:r.visual_review?.limitations||[],license:r.license_status||"unknown" };
}
const priority=["dig-023","ext-006","gra-004","dig-031","dig-013","gra-007","dig-003","ext-002","gra-014","dig-032","ext-009","gra-002"];
export function sortReferences(refs:Reference[]) {
  const rank=(id:string)=>priority.includes(id)?priority.indexOf(id):priority.length;
  return [...refs].sort((a,b)=>rank(a.id)-rank(b.id));
}
export type Filters = { query:string; category:string; style:string; savedOnly:boolean };
export function filterReferences(refs:Reference[], f:Filters, saved:string[], aliases?:(r:Reference)=>string[]) {
  const terms=f.query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  const favorites=new Set(saved);
  return refs.filter(r=>
    (!f.category||r.category===f.category)&&(!f.style||r.styles.includes(f.style))&&
    (!f.savedOnly||favorites.has(r.id))&&terms.every(t=>[r.id,r.title,r.category,categories[r.category],...r.styles,...r.tags,...r.observations,r.principle,...(aliases?.(r)||[])].join(" ").toLowerCase().includes(t)));
}
export type Deliverable="code"|"figma"|"direction"|"audit"|"motion";
export type MotionMode="auto"|"restrained"|"expressive"|"none";
export type PromptOptions = {
  project:string; style:string; deliverable:Deliverable; motion:MotionMode; language:"en"|"id";
  icons:string; brief:string; anti:boolean; reuse:boolean; external:boolean;
};
export type Preset = Pick<PromptOptions,"project"|"style"|"deliverable"|"motion"|"brief"> & { title:string; desc:string };
export const presets:Preset[]=[
  {title:"Landing page",desc:"Editorial, SaaS or product launch",project:"marketing-landing",style:"editorial",deliverable:"code",motion:"expressive",brief:"Create a landing page with a clear product promise, purposeful motion and a functional conversion path."},
  {title:"SaaS dashboard",desc:"Dense, clear, reusable UI",project:"saas-dashboard",style:"dense-functional",deliverable:"code",motion:"restrained",brief:"Design an accessible dashboard with real information hierarchy, filters and loading, empty and error states."},
  {title:"Mobile application",desc:"Native patterns and user flows",project:"mobile-utility",style:"minimal",deliverable:"code",motion:"restrained",brief:"Design the primary mobile user journey with navigation, input validation and realistic states."},
  {title:"Figma design system",desc:"Native frames and components",project:"design-system",style:"minimal",deliverable:"figma",motion:"restrained",brief:"Create a native editable Figma design system with semantic variables, auto layout, components and variants."},
  {title:"Portfolio / studio",desc:"Distinctive typography and projects",project:"portfolio",style:"editorial",deliverable:"code",motion:"expressive",brief:"Create a minimal editorial portfolio with selected projects, mixed media case studies and purposeful reveals."},
  {title:"Brand identity",desc:"Visual language and applications",project:"brand-identity",style:"typography-led",deliverable:"direction",motion:"none",brief:"Develop an original identity system with typography, color, mark, composition and representative applications."},
  {title:"Motion campaign",desc:"Storyboards, kinetic type, timing",project:"motion-ad",style:"typography-led",deliverable:"motion",motion:"expressive",brief:"Create a motion campaign with a clear narrative, scene timings, typography, camera, transitions and sound cues."},
  {title:"UI polish / audit",desc:"Improve an existing project",project:"saas-dashboard",style:"",deliverable:"audit",motion:"restrained",brief:"Audit an existing interface. Preserve working product flows and existing reusable components; improve hierarchy, spacing, typography and interaction."}
];
export const sources=[
  ["Pinterest","Visual exploration","https://www.pinterest.com/"],
  ["Dribbble","UI concepts and motion","https://dribbble.com/tags/landing-page-animation"],
  ["Behance","Identity, editorial and campaigns","https://www.behance.net/"],
  ["Awwwards","Interactive websites and scroll","https://www.awwwards.com/websites/scrolling/"],
  ["Lapa Ninja","Landing page structure","https://www.lapa.ninja/"],
  ["Siteinspire","Editorial web and portfolios","https://www.siteinspire.com/"],
  ["Recent","Creative direction and motion","https://recent.design/"],
  ["Mobbin","Application flows","https://mobbin.com/"],
  ["Figma Community","Editable kits and prototypes","https://www.figma.com/community"],
  ["Showreel.Design","Brand films and CGI","https://showreel.design/"],
  ["Motion","Animation examples","https://motion.dev/examples"],
  ["GSAP","Timeline and scroll patterns","https://gsap.com/docs/v3/Plugins/ScrollTrigger/"]
];
export function makePrompt(o:PromptOptions, projects:Profile[],styles:Profile[], selected:(Pick<Reference,"id"|"title"|"source"> & {evidence?:string})[]) {
  const id=o.language==="id", t=(en:string,bahasa:string)=>id?bahasa:en;
  const project=projects.find(p=>p.id===o.project)?.label||humanize(o.project);
  const style=styles.find(s=>s.id===o.style)?.label||t("Recommend based on function and audience","Rekomendasikan sesuai fungsi dan audiens");
  const goals:Record<Deliverable,[string,string]>={
    code:["Audit the existing stack, then implement working UI with real actions and responsive states.","Audit stack yang ada, lalu implementasikan UI berfungsi dengan aksi nyata dan state responsif."],
    figma:["Create editable native Figma frames using authenticated MCP and native variables, auto layout, instances and variants. Do not write production code. If unavailable, deliver a handoff and explicitly report the limitation.","Buat frame native editable melalui Figma MCP yang terautentikasi, variables, auto layout, instances dan variants. Jangan tulis production code. Jika akses tidak tersedia, berikan handoff dan laporkan batasannya."],
    direction:["Deliver art direction, moodboard, tokens and adaptation notes. Do not default to code.","Berikan art direction, moodboard, token dan catatan adaptasi. Jangan langsung membuat kode."],
    audit:["Audit actual screens and identify concrete issues, fixes and acceptance checks.","Audit layar nyata dan identifikasi masalah, perbaikan serta kriteria penerimaan."],
    motion:["Deliver a storyboard, scene timings, camera, transitions, easing, sound cues and static fallback. Render only with available tools.","Berikan storyboard, timing scene, kamera, transisi, easing, sound cue dan fallback statis. Render hanya dengan alat yang tersedia."]
  };
  const movements:Record<MotionMode,[string,string]>={
    auto:["Recommend motion only where useful; specify triggers, timing, easing and reduced motion.","Rekomendasikan motion yang memiliki tujuan; tentukan trigger, timing, easing dan reduced motion."],
    restrained:["Prefer subtle feedback and microinteractions; specify timing, easing and reduced motion.","Utamakan feedback halus dan microinteraction; tentukan timing, easing dan reduced motion."],
    expressive:["Explore reveals, scroll-linked sequences or kinetic type where justified. Specify timing, easing, interruption and reduced motion; never hijack scroll.","Eksplorasi reveal, scroll-linked atau kinetic type jika sesuai. Tentukan timing, easing, interupsi dan reduced motion; jangan membajak scroll."],
    none:["Keep the result static; no decorative animation.","Jaga hasil statis; tanpa animasi dekoratif."]
  };
  const steps=[t("Read the project context and inspect 4–8 relevant references. Adapt principles rather than copying artwork.","Baca konteks proyek dan inspeksi 4–8 referensi yang relevan. Adaptasi prinsip, bukan menyalin karya.")];
  if(o.external)steps.push(t("Fill reference gaps using Dribbble, Behance, Awwwards, Figma Community, Mobbin or original sites. Distinguish metadata from visual inspection.","Lengkapi referensi dari Dribbble, Behance, Awwwards, Figma Community, Mobbin atau situs asli. Bedakan metadata dan inspeksi visual."));
  steps.push(t("Define hierarchy, typography, color roles, grid, spacing, contrast and accessibility.","Tentukan hierarki, tipografi, peran warna, grid, spacing, kontras dan aksesibilitas."));
  if(o.anti)steps.push(t("Apply anti-slop checks: no generic layouts, purposeless effects, fake metrics or dead controls.","Terapkan anti-slop: hindari layout generik, efek tanpa fungsi, statistik palsu dan kontrol mati."));
  if(o.reuse)steps.push(t("Reuse tokens, primitives, composite and domain components; cover states, variants and breakpoints.","Gunakan ulang token, primitive, composite dan komponen domain; cakup state, variants dan breakpoint."));
  if(o.icons!=="none")steps.push(o.icons==="auto"?t("Choose one suitable icon family and use it consistently.","Pilih satu keluarga ikon dan gunakan konsisten."):t("Use "+o.icons+" consistently.","Gunakan "+o.icons+" secara konsisten."));
  steps.push(movements[o.motion][id?1:0],goals[o.deliverable][id?1:0],t("Verify the output against the brief, actual interactions and accessibility. Report sources, design decisions and tool limitations.","Validasi keluaran terhadap brief, interaksi nyata dan aksesibilitas. Laporkan sumber, keputusan desain dan batasan alat."));
  const lines=[t("Use the Dexotic Design Atlas skill (dexotic-design-atlas).","Gunakan skill Dexotic Design Atlas (dexotic-design-atlas)."),"",t("Project type","Jenis proyek")+": "+project,t("Visual style","Gaya visual")+": "+style,"Brief: "+(o.brief.trim()||t("Inspect the project context first.","Tinjau konteks proyek terlebih dahulu.")),"",t("WORKFLOW","ALUR KERJA"),...steps.map((s,i)=>(i+1)+". "+s)];
  if(selected.length)lines.push("",t("SELECTED REFERENCES","REFERENSI PILIHAN"),...selected.map(r=>"- "+r.id+": "+r.title+" ("+(r.source||"local catalog")+")"+(r.evidence?" ["+r.evidence+"]":"")),t("Check relevance; do not force mismatched references. Resolve external IDs using scripts/discover.py; inspect original pages and live motion. Use reference_assets.py only for checksum-backed Pinterest IDs.","Periksa kecocokan; jangan memaksakan referensi yang tidak relevan. Cari ID eksternal dengan scripts/discover.py; inspeksi halaman dan motion aktual. Gunakan reference_assets.py hanya untuk ID Pinterest dengan checksum."));
  lines.push("",t("Never claim inspection, rendering or canvas editing unless actually performed.","Jangan klaim inspeksi, render atau edit canvas jika belum benar-benar dilakukan."));
  return lines.join("\n");
}
export const agents=[["interactive","Choose interactively"],["all","All supported agents"],["four","Claude Code + Codex + OpenCode + Hermes"],["claude-code","Claude Code"],["codex","Codex"],["opencode","OpenCode"],["hermes-agent","Hermes"],["cursor","Cursor"],["gemini-cli","Gemini CLI"]];
export function makeInstallCommand(agent:string,global:boolean){
  const id=agents.some(a=>a[0]===agent)?agent:"interactive";
  const args=id==="all"?" --agent '*' -y":id==="four"?" -a claude-code codex opencode hermes-agent":id==="interactive"?"":" -a "+id;
  return "npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas"+args+(global?" -g":"");
}
