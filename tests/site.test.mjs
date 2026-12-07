import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import { normalizeReference, filterReferences, makePrompt, makeInstallCommand, presets, safeURL, sortReferences } from "../lib/atlas.ts";
const root=new URL("../skills/dexotic-design-atlas/references/",import.meta.url);
const read=name=>JSON.parse(readFileSync(new URL(name,root),"utf8"));
const refs=sortReferences(read("catalog.json").references.map(normalizeReference));
const projects=read("project-profiles.json").projects,styles=read("style-profiles.json").styles;
test("catalog maps all references without duplicate IDs",()=>{assert.equal(refs.length,337);assert.equal(new Set(refs.map(r=>r.id)).size,refs.length);assert.equal(refs[0].id,"dig-023");assert.ok(refs.every(r=>r.thumb.endsWith(".webp")&&r.width>0&&r.height>0));});
test("category, style, search and saved filters combine",()=>{const r=refs.find(x=>x.styles.length);const found=filterReferences(refs,{query:r.id,category:r.category,style:r.styles[0],savedOnly:true},[r.id]);assert.deepEqual(found.map(x=>x.id),[r.id]);assert.equal(filterReferences(refs,{query:"nonexistent-query-728839",category:"",style:"",savedOnly:false},[]).length,0);});
test("all eight presets map to real project and style profiles",()=>{assert.equal(presets.length,8);for(const p of presets){assert.ok(projects.some(x=>x.id===p.project),p.project);assert.ok(!p.style||styles.some(x=>x.id===p.style),p.style);}});
test("Figma prompt respects language, selected IDs and no-code output",()=>{const p={...presets[3],language:"id",icons:"Lucide",anti:true,reuse:true,external:true};const prompt=makePrompt(p,projects,styles,[refs[0]]);assert.ok(prompt.includes("ALUR KERJA"));assert.ok(prompt.includes("Figma MCP"));assert.ok(prompt.includes("Jangan tulis production code"));assert.ok(prompt.includes(refs[0].id));assert.ok(prompt.includes("Lucide"));});
test("installer command is global by default selection and allowlists agents",()=>{assert.equal(makeInstallCommand("all",true),"npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas --agent '*' -y -g");assert.ok(makeInstallCommand("codex",false).endsWith("-a codex"));assert.ok(!makeInstallCommand("bad; command",false).includes("bad"));});
test("reference URLs reject unsafe schemes",()=>{assert.equal(safeURL("javascript:alert(1)"),null);assert.ok(safeURL("https://example.com/"));});

import {categoryLabel,projectLabels,styleLabels,localizePreset,localizeBrief,localePath} from "../lib/i18n.ts";
import {getSiteConfig,languageURLs} from "../lib/site-config.ts";
import {facts,questions,copy} from "../lib/site-content.ts";
test("language routes and localized labels preserve IDs",()=>{
 assert.equal(localePath("id"),"/");assert.equal(localePath("en"),"/en/");
 assert.deepEqual(projectLabels(projects,"en").map(p=>p.id),projects.map(p=>p.id));
 assert.deepEqual(styleLabels(styles,"id").map(p=>p.id),styles.map(p=>p.id));
 assert.equal(projectLabels(projects,"en").find(p=>p.id==="marketing-landing").label,"Marketing landing page");
 assert.equal(styleLabels(styles,"id").find(p=>p.id==="typography-led").label,"Fokus tipografi");
 assert.equal(categoryLabel("branding-identity","Brand identity","id"),"Identitas merek");
});
test("preset localization changes stock brief but preserves custom user text",()=>{
 for(const p of presets){const id=localizePreset(p,"id");assert.equal(id.project,p.project);assert.notEqual(id.brief,p.brief);assert.equal(localizeBrief(id.brief,presets,"en"),p.brief);}
 assert.equal(localizeBrief("My custom brief",presets,"id"),"My custom brief");
});
test("production origin and reciprocal language URLs are validated",()=>{
 assert.deepEqual(getSiteConfig({}),{origin:null,indexable:false});
 assert.deepEqual(getSiteConfig({SITE_URL:"https://atlas.dexotic.digital"}),{origin:"https://atlas.dexotic.digital",indexable:true});
 assert.deepEqual(languageURLs("https://atlas.dexotic.digital"),{id:"https://atlas.dexotic.digital/",en:"https://atlas.dexotic.digital/en/","x-default":"https://atlas.dexotic.digital/"});
 assert.equal(getSiteConfig({SITE_URL:"https://atlas.dexotic.digital",VERCEL_ENV:"preview"}).indexable,false);
 assert.equal(getSiteConfig({VERCEL_PROJECT_PRODUCTION_URL:"atlas-demo.vercel.app"}).origin,"https://atlas-demo.vercel.app");
 for(const url of ["http://localhost:3000","https://example.com","https://localhost","https://127.0.0.1","https://atlas.dexotic.digital/path","https://u:p@atlas.dexotic.digital/","https://atlas.dexotic.digital/?x=1"])assert.equal(getSiteConfig({SITE_URL:url}).origin,null,url);
});
test("crawlable facts and bilingual answers reflect catalog and installation",()=>{
 const counts={count:refs.length,categories:new Set(refs.map(r=>r.category)).size,styles:styles.length,projects:projects.length};
 for(const locale of ["id","en"]){const info=facts(counts,locale);assert.ok(info.includes(String(refs.length)));assert.equal(questions(locale).length,6);assert.ok(questions(locale).some(q=>q.answer.includes("npx skills add rikoarik/design-atlas-skills")));assert.ok(copy[locale].title.includes("Dexotic Design Atlas"));}
 assert.notEqual(copy.id.title,copy.en.title);
});

test("localized search aliases can match translated category names",()=>{
 const found=filterReferences(refs,{query:"identitas merek",category:"branding-identity",style:"",savedOnly:false},[],r=>[categoryLabel(r.category,r.category,"id")]);
 assert.ok(found.length>0);assert.ok(found.every(r=>r.category==="branding-identity"));
});

import {filterOnline,validateOnline} from "../lib/online-gallery.ts";
const extended=validateOnline(JSON.parse(readFileSync(new URL("../skills/dexotic-design-atlas/references/online-gallery.json",import.meta.url),"utf8")).entries);
test("extended online gallery has distinct design and motion references",()=>{
 assert.equal(extended.length,78);
 assert.equal(extended.filter(e=>e.kind==="design").length,33);
 assert.equal(extended.filter(e=>e.kind==="motion").length,45);
 assert.equal(extended.filter(e=>e.evidence==="thumbnail-reviewed").length,14);
 const filtered=filterOnline(extended,{query:"",kind:"motion",provider:"",group:"",tech:"GSAP",style:""});
 assert.ok(filtered.length>=10&&filtered.every(e=>e.kind==="motion"&&e.technologies.includes("GSAP")));
});
