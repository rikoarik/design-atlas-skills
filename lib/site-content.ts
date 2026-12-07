import type { Locale } from "./i18n";
export type Counts={count:number;categories:number;styles:number;projects:number;onlineDesign?:number;onlineMotion?:number};
export const copy={
 id:{title:"Dexotic Design Atlas — Skill Desain AI & Referensi Visual",description:"Jelajahi referensi visual terkurasi, buat prompt desain, dan gunakan Dexotic Design Atlas di Claude Code, Codex, OpenCode, Hermes, Figma MCP, dan lainnya."},
 en:{title:"Dexotic Design Atlas — AI Design Skill & Visual References",description:"Browse curated visual references, build design prompts, and use Dexotic Design Atlas with Claude Code, Codex, OpenCode, Hermes, Figma MCP, and more."}
};
export function facts(c:Counts,locale:Locale){
 const extra=c.onlineDesign!==undefined&&c.onlineMotion!==undefined?(locale==="id"?` Indeks online tambahan berisi ${c.onlineDesign} karya desain dan ${c.onlineMotion} referensi motion, tanpa membundel gambar baru.`:` The extended online index adds ${c.onlineDesign} design works and ${c.onlineMotion} motion references without bundling new images.`):"";
 return (locale==="id"
 ?`Dexotic Design Atlas adalah paket Agent Skills untuk memilih referensi, menyusun arah kreatif, merancang komponen reusable, dan memeriksa kualitas visual. Katalog saat ini berisi ${c.count} referensi gambar online, ${c.categories} kategori desain, ${c.styles} profil gaya, dan ${c.projects} tipe proyek.`
 :`Dexotic Design Atlas is an Agent Skills package for selecting references, defining creative direction, designing reusable components, and reviewing visual quality. The current catalog contains ${c.count} online reference images, ${c.categories} design categories, ${c.styles} style profiles, and ${c.projects} project types.`)+extra;
}
export function questions(locale:Locale):{question:string;answer:string}[]{
 if(locale==="id")return [
  {question:"Apa itu Dexotic Design Atlas?",answer:"Skill desain portabel dan perpustakaan visual untuk website, aplikasi mobile, dasbor, branding, editorial, motion, 3D, serta media desain lainnya. Skill memilih referensi sesuai jenis proyek dan gaya, lalu mengubah pengamatan menjadi keputusan desain."},
  {question:"Bagaimana cara instal skill secara global?",answer:"Jalankan npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas -g di terminal. Pilih AI harness yang didukung. Instalasi membawa instruksi, katalog dan skrip ringan untuk digunakan lintas proyek. Gambar diunduh sesuai kebutuhan, bukan saat instalasi."},
  {question:"AI apa saja yang bisa menggunakan skill ini?",answer:"Paket memakai format Agent Skills. Jalur instalasi Claude Code, Codex, OpenCode, dan Hermes telah diuji. Client lain harus mendukung penemuan skill atau membaca SKILL.md secara langsung. Kemampuan inspeksi gambar bergantung pada model dan tool."},
  {question:"Bisakah membuat desain langsung di Figma?",answer:"Bisa melalui client Figma MCP yang mendukung penulisan canvas, dengan autentikasi dan izin edit. Skill memberi arahan, token, auto layout, komponen, dan variants. Instalasi skill tidak otomatis menghubungkan Figma MCP."},
  {question:"Apakah Prompt Studio membutuhkan API key?",answer:"Tidak. Prompt Studio menyusun instruksi dari template, brief, gaya, pilihan output, motion, serta ID referensi di browser. Kamu menyalin prompt tersebut ke AI pilihanmu; website tidak memanggil model AI."},
  {question:"Bolehkah memakai gambar referensi untuk produk komersial?",answer:"Gambar pihak ketiga disediakan untuk studi visual. Hak pakai tiap karya belum sepenuhnya diverifikasi. Periksa sumber dan lisensinya sebelum digunakan kembali. Lisensi MIT kode dan instruksi asli tidak mencakup semua gambar referensi."}
 ];
 return [
  {question:"What is Dexotic Design Atlas?",answer:"A portable design skill and visual reference library for websites, mobile apps, dashboards, branding, editorial, motion, 3D, and other design media. The skill selects references by project and style, then translates observations into design decisions."},
  {question:"How do I install the skill globally?",answer:"Run npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas -g in your terminal. Choose a supported AI harness. The installation includes lightweight instructions, metadata and scripts for use across projects. Images are fetched only when needed."},
  {question:"Which AI agents support the skill?",answer:"The package uses the Agent Skills format. Installation paths for Claude Code, Codex, OpenCode, and Hermes have been tested. Other clients need compatible discovery or the ability to read SKILL.md directly. Visual inspection depends on the model and tools."},
  {question:"Can it create editable designs in Figma?",answer:"Yes, through a Figma MCP client with canvas-write support, authentication and edit permission. The skill guides tokens, auto layout, components and variants. Installing the skill does not connect Figma MCP automatically."},
  {question:"Does Prompt Studio need an API key?",answer:"No. Prompt Studio assembles instructions from templates, briefs, styles, deliverables, motion and selected reference IDs in your browser. Copy the resulting prompt to your chosen agent; the website does not call an AI model."},
  {question:"Can I use the reference images commercially?",answer:"Third-party images are provided for visual study. Reuse rights have not been fully verified. Check each source and license before reuse. The MIT license for original code and instructions does not cover all reference images."}
 ];
}
