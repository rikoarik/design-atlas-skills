"use client";
import { useEffect,useRef,useState } from "react";
import Image from "next/image";
import { ArrowUpRight,Github } from "lucide-react";
import { agents,makeInstallCommand,sources,type Profile,type Reference } from "@/lib/atlas";
import { useAtlasStore } from "@/lib/store";
import { ActionLink,CopyButton,SectionHead } from "./ui";
import { Gallery } from "./gallery";
import { PromptStudio } from "./prompt-studio";
import { MotionLab,useAtlasMotion } from "./motion";

const repo="https://github.com/rikoarik/design-atlas-skills";
function Brand(){return <a className="brand" href="#top" aria-label="Dexotic Design Atlas home"><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M2 2h13v13H2zM17 2h13v13H17zM2 17h13v13H2z" fill="currentColor"/><path d="M17 17h13v13H17z" fill="#ed542f"/><path d="M17 30 30 17" stroke="#f5f3ed" strokeWidth="2"/></svg><span>dexotic<span className="brand-light">/atlas</span></span></a>}
const heroTiles=[["dig-023","folio-a","01 / WEB & TYPE"],["ext-006","folio-b","02 / 3D"],["gra-004","folio-c","03 / IDENTITY"],["dig-031","folio-d","04 / PRODUCT"]];
function Hero({refs,projects,styles}:{refs:Reference[];projects:Profile[];styles:Profile[]}){
  return <><section id="top" className="hero shell"><div className="hero-copy">
    <div className="overline" data-hero-sub><span className="status-dot"/> A PORTABLE DESIGN SKILL <span className="slash">/</span> AGENT SKILLS</div>
    <h1><span className="hero-line-wrap"><span data-hero-line>Make design</span></span><span className="hero-line-wrap"><em data-hero-line>intentional.</em></span></h1>
    <p className="hero-description" data-hero-sub>A visual library and design workflow for every compatible AI harness. Find the right reference, build a clear creative direction, and turn it into Figma, code, or motion.</p>
    <div className="actions"><ActionLink dark href="#explore">Explore the atlas</ActionLink><ActionLink href="#prompts">Build a prompt</ActionLink></div>
    <p className="micro">Claude Code · Codex · OpenCode · Hermes · and more</p></div>
    <div className="hero-gallery" data-hero-visual aria-label="Selected visual references">{heroTiles.map(([id,cls,label])=>{const r=refs.find(x=>x.id===id);return r?<div className={"folio "+cls} data-hero-tile key={id}><Image src={r.thumb} alt={r.title} width={r.width} height={r.height} sizes="(max-width:760px) 50vw, 25vw" priority/><span>{label}</span></div>:null})}<div className="folio-label">VISUAL INDEX<br/><strong>001—{refs.length}</strong></div></div>
  </section><section className="stats shell" aria-label="Collection statistics">{[[refs.length,"Visual references"],[new Set(refs.map(r=>r.category)).size,"Design categories"],[styles.length,"Style profiles"],[projects.length,"Project types"]].map(([n,label])=><div key={label}><strong>{n}</strong><span>{label}</span></div>)}<div className="stats-note">Curated, not copied.<br/>Inspect the work. Adapt the principle.</div></section></>;
}
function Discovery(){return <section className="section shell source-section" id="sources"><SectionHead index="04 / DISCOVERY" title="Go beyond one source" description="Find real product flows, creative websites, native design kits and motion examples. Inspect original work before applying its principles."/><div className="sources-list">{sources.map(([name,desc,url])=><a key={name} className="source-link" href={url} target="_blank" rel="noreferrer"><strong>{name}</strong><ArrowUpRight size={17}/><small>{desc}</small></a>)}</div></section>}
function Install(){const [agent,setAgent]=useState("interactive"),[global,setGlobal]=useState(true);const command=makeInstallCommand(agent,global);return <section id="install" className="install-section"><div className="shell install-layout"><div><div className="overline">05 / INSTALL THE SKILL</div><h2>One atlas.<br/>Many agents<span className="accent">.</span></h2><p>Install once for your user account or into a single project. The entire reference library and skill instructions stay available locally, independent of this website.</p><a className="install-docs" href={repo} target="_blank" rel="noreferrer">Read the repository documentation <ArrowUpRight size={14}/></a></div><div className="install-box"><label>Choose your AI harness<select value={agent} onChange={e=>setAgent(e.target.value)}>{agents.map(([id,label])=><option key={id} value={id}>{label}</option>)}</select></label><label className="install-check"><input type="checkbox" checked={global} onChange={e=>setGlobal(e.target.checked)}/> Global installation (user scope)</label><div className="terminal"><div className="terminal-top"><span>TERMINAL / SKILLS CLI</span><CopyButton value={command} light/></div><pre>{command}</pre></div><p className="fineprint">Requires compatible Node.js, Git and a supported AI harness. Installing the skill does not configure Figma MCP.</p></div></div></section>}
export default function AtlasSite({refs,projects,styles}:{refs:Reference[];projects:Profile[];styles:Profile[]}){
  const root=useRef<HTMLElement>(null);useAtlasMotion(root);
  useEffect(()=>{void useAtlasStore.persist.rehydrate()},[]);
  return <><a href="#main" className="skip">Skip to content</a><header className="nav shell"><Brand/><nav aria-label="Main navigation"><a href="#explore">Gallery</a><a href="#prompts">Prompt studio</a><a href="#motion">Motion</a></nav><a className="nav-install" href="#install">Install skill <ArrowUpRight size={14}/></a></header><main id="main" ref={root}><Hero refs={refs} projects={projects} styles={styles}/><Gallery refs={refs} styles={styles}/><PromptStudio refs={refs} projects={projects} styles={styles}/><MotionLab/><Discovery/><Install/></main><footer className="footer shell"><Brand/><p>Independent visual study. Built for the Agent Skills format.</p><a className="inline-flex items-center gap-2" href={repo} target="_blank" rel="noreferrer"><Github size={17}/> GitHub <ArrowUpRight size={14}/></a></footer></>;
}
