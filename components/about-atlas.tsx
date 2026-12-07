"use client";
import {facts,questions,type Counts} from "@/lib/site-content";
import {useLocale} from "./use-locale";
import {SectionHead} from "./ui";
export function AboutAtlas(counts:Counts){
 const {locale,t}=useLocale();
 return <section id="about" className="section shell">
  <SectionHead index={t("ABOUT / HOW IT WORKS","TENTANG / CARA KERJA")} title={t("A design skill, not a template","Skill desain, bukan template")} description={t("Understand the collection, installation, and the difference between design guidance and tool execution.","Kenali koleksi, instalasi, serta perbedaan arahan desain dan eksekusi melalui tool.")}/>
  <div className="about-grid"><div className="about-summary"><p>{facts(counts,locale)}</p><p>{t("Start with the product brief. Inspect relevant references and adapt their principles rather than copying a design. Apply anti-slop checks, semantic design tokens, reusable components, and a consistent icon family.","Mulai dari brief produk. Amati referensi yang relevan dan adaptasi prinsipnya, bukan menyalin desain. Terapkan pemeriksaan anti-slop, token semantik, komponen reusable, serta keluarga ikon yang konsisten.")}</p><p><a href="https://github.com/rikoarik/design-atlas-skills" target="_blank" rel="noreferrer">{t("Read the skill documentation","Baca dokumentasi skill")}</a></p></div>
  <div className="about-answers" aria-label={t("Frequently asked questions","Pertanyaan umum")}>{questions(locale).map((item,i)=><details key={item.question} open={i===0?true:undefined}><summary>{item.question}</summary><p>{item.answer}</p></details>)}</div></div>
 </section>;
}
