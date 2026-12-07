"use client";
import { useMemo,useState } from "react";
import { Download,X } from "lucide-react";
import { makePrompt,presets,type Profile,type Reference,type PromptOptions } from "@/lib/atlas";
import { useAtlasStore } from "@/lib/store";
import { CopyButton,SectionHead } from "./ui";
const initial:PromptOptions={project:presets[0].project,style:presets[0].style,deliverable:presets[0].deliverable,motion:presets[0].motion,brief:presets[0].brief,language:"en",icons:"auto",anti:true,reuse:true,external:true};
export function PromptStudio({refs,projects,styles}:{refs:Reference[];projects:Profile[];styles:Profile[]}){
  const [options,setOptions]=useState(initial),[preset,setPreset]=useState(0);
  const selectedIds=useAtlasStore(s=>s.selected),toggle=useAtlasStore(s=>s.toggleSelected),clear=useAtlasStore(s=>s.clearSelected);
  const selected=useMemo(()=>refs.filter(r=>selectedIds.includes(r.id)),[refs,selectedIds]);
  const prompt=useMemo(()=>makePrompt(options,projects,styles,selected),[options,projects,styles,selected]);
  function change<K extends keyof PromptOptions>(key:K,value:PromptOptions[K]){setOptions(s=>({...s,[key]:value}));setPreset(-1)}
  function download(){const u=URL.createObjectURL(new Blob([prompt],{type:"text/plain;charset=utf-8"}));const a=document.createElement("a");a.href=u;a.download="dexotic-design-prompt.txt";a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
  return <section id="prompts" className="section studio"><div className="shell">
    <SectionHead index="02 / PROMPT STUDIO" title="Start with a brief" description="Choose a starting point, customize medium and style, and copy a ready-to-use instruction for your agent."/>
    <div className="preset-grid" aria-label="Prompt templates">{presets.map((p,i)=><button type="button" className="preset" key={p.title} aria-pressed={preset===i} onClick={()=>{setPreset(i);const {project,style,deliverable,motion,brief}=p;setOptions(s=>({...s,project,style,deliverable,motion,brief}))}}><span className="num">{String(i+1).padStart(2,"0")}</span><strong>{p.title}</strong><span>{p.desc}</span></button>)}</div>
    <div className="builder"><form className="builder-form" onSubmit={e=>e.preventDefault()}><div className="builder-title"><span className="step-index">A.</span><h3>Define the project</h3></div>
      <div className="fields">
        <label>Project type<select value={options.project} onChange={e=>change("project",e.target.value)}>{projects.map(p=><option key={p.id} value={p.id}>{p.label}</option>)}</select></label>
        <label>Visual style<select value={options.style} onChange={e=>change("style",e.target.value)}><option value="">Let Atlas recommend</option>{styles.map(p=><option key={p.id} value={p.id}>{p.label}</option>)}</select></label>
        <label>Deliverable<select value={options.deliverable} onChange={e=>change("deliverable",e.target.value as PromptOptions["deliverable"])}><option value="code">Implement in code</option><option value="figma">Editable Figma design</option><option value="direction">Art direction / moodboard</option><option value="audit">Design review / redesign</option><option value="motion">Motion / storyboard</option></select></label>
        <label>Motion<select value={options.motion} onChange={e=>change("motion",e.target.value as PromptOptions["motion"])}><option value="auto">Purposeful, recommend</option><option value="restrained">Subtle / microinteractions</option><option value="expressive">Expressive / scroll & cinematic</option><option value="none">Static / no motion</option></select></label>
        <label>Prompt language<select value={options.language} onChange={e=>change("language",e.target.value as PromptOptions["language"])}><option value="en">English</option><option value="id">Bahasa Indonesia</option></select></label>
        <label>Icon direction<select value={options.icons} onChange={e=>change("icons",e.target.value)}><option value="auto">Match the project</option>{["Lucide","Phosphor","Tabler","Material Symbols"].map(i=><option key={i}>{i}</option>)}<option value="none">No icon family required</option></select></label>
      </div>
      <label>What are you building?<textarea rows={4} value={options.brief} onChange={e=>change("brief",e.target.value)} placeholder="Describe your audience, product, content and desired result…"/></label>
      <fieldset className="checks"><legend>Quality requirements</legend>{([["anti","Anti-slop visual review"],["reuse","Reusable components / tokens"],["external","Research external references"]] as const).map(([key,label])=><label key={key}><input type="checkbox" checked={options[key]} onChange={e=>change(key,e.target.checked)}/> {label}</label>)}</fieldset>
      <div className="selection-info"><span>Reference shortlist {selected.length>0&&<button className="text-button clear-selection" type="button" onClick={clear}>Clear</button>}</span><div className="selection-chips">{selected.length?selected.map(r=><button type="button" className="selection-chip" title={r.title} key={r.id} onClick={()=>toggle(r.id)} aria-label={"Remove "+r.id}>{r.id} <X size={12}/></button>):<span className="muted">No references selected. Add from the gallery.</span>}</div></div>
    </form><div className="prompt-output"><div className="output-head"><div><span className="step-index">B.</span><h3>Your prompt</h3></div><CopyButton value={prompt} label="Copy prompt" light/></div><textarea aria-label="Generated design prompt" readOnly spellCheck={false} value={prompt}/><div className="output-foot"><span>Ready for any compatible agent.</span><button type="button" className="text-button" onClick={download}>Download .txt <Download size={14}/></button></div></div></div>
  </div></section>;
}
