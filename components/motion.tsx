"use client";
import { useEffect, useRef, useState, type RefObject } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import Lenis from "lenis";
import { RotateCcw } from "lucide-react";
import { SectionHead, ActionLink } from "./ui";
import {useLocale} from "./use-locale";


export function useAtlasMotion(root:RefObject<HTMLElement|null>){
  useEffect(()=>{
    const scope=root.current;if(!scope)return;
    gsap.registerPlugin(ScrollTrigger);
    const mm=gsap.matchMedia();
    mm.add("(prefers-reduced-motion: no-preference)",()=>{
      const lenis=new Lenis({autoRaf:false,smoothWheel:true,syncTouch:false,anchors:true,allowNestedScroll:true});
      lenis.on("scroll",()=>ScrollTrigger.update());
      const tick=(t:number)=>lenis.raf(t*1000);
      gsap.ticker.add(tick);
      const timeline=gsap.timeline({defaults:{ease:"power3.out"}});
      timeline.from("[data-hero-line]",{yPercent:105,duration:.88,stagger:.11})
        .from("[data-hero-tile]",{clipPath:"inset(0 0 100% 0)",duration:.85,stagger:.095},.08)
        .from("[data-hero-sub]",{y:14,opacity:0,duration:.5,stagger:.07},.40);
      gsap.utils.toArray<HTMLElement>("[data-reveal]",scope).forEach(el=>{
        gsap.from(el,{y:22,opacity:.48,duration:.72,ease:"power2.out",scrollTrigger:{trigger:el,start:"top 92%",once:true}});
      });
      const media=gsap.matchMedia();
      media.add("(min-width: 1000px)",()=>{
        gsap.to("[data-hero-visual]",{y:34,ease:"none",scrollTrigger:{trigger:"#top",start:"top top",end:"bottom top",scrub:true}});
      },scope);
      let frame=0;
      const observer=new ResizeObserver(()=>{cancelAnimationFrame(frame);frame=requestAnimationFrame(()=>ScrollTrigger.refresh())});
      observer.observe(scope);
      return ()=>{observer.disconnect();cancelAnimationFrame(frame);media.revert();gsap.ticker.remove(tick);lenis.destroy()};
    },scope);
    return ()=>mm.revert();
  },[root]);
}
type Mode="stagger"|"mask"|"layout";
const examples:{mode:Mode;title:string;description:string}[]=[
  {mode:"stagger",title:"01 / Stagger",description:"Sequence & hierarchy"},
  {mode:"mask",title:"02 / Mask reveal",description:"Editorial typography"},
  {mode:"layout",title:"03 / Layout shift",description:"State transitions"}
];
function MotionExample({mode,title,description}:typeof examples[number]){
  const {t}=useLocale();
  const button=useRef<HTMLButtonElement>(null),context=useRef<gsap.Context|null>(null);
  const [reduced,setReduced]=useState(false);
  useEffect(()=>{const media=matchMedia("(prefers-reduced-motion: reduce)");const sync=()=>{setReduced(media.matches);if(media.matches)context.current?.revert()};sync();media.addEventListener("change",sync);return ()=>{media.removeEventListener("change",sync);context.current?.revert()}},[]);
  function replay(){
    if(!button.current||matchMedia("(prefers-reduced-motion: reduce)").matches)return;
    context.current?.revert();
    context.current=gsap.context(()=>{
      if(mode==="stagger")gsap.from(".motion-bars i",{scaleY:.08,opacity:.5,duration:.65,stagger:.07,ease:"power3.out"});
      if(mode==="mask")gsap.from(".mask-art",{clipPath:"inset(0 100% 0 0)",x:-20,duration:.8,ease:"power3.out"});
      if(mode==="layout")gsap.from(".layout-art i",{x:28,scale:.8,opacity:.3,duration:.55,stagger:.09,ease:"power3.out"});
    },button.current);
  }
  return <article><button ref={button} type="button" onClick={replay} className={"motion-stage "+(mode==="mask"?"mask-stage":mode==="layout"?"layout-stage":"")} aria-label={reduced?t("Motion disabled by your preference","Motion dinonaktifkan sesuai preferensi"):t("Replay ","Putar ulang ")+title} disabled={reduced} data-lenis-prevent>
    {mode==="stagger"?<div className="motion-bars" aria-hidden>{Array.from({length:5},(_,i)=><i key={i}/>)}</div>:mode==="mask"?<span className="mask-art" aria-hidden>Aa<span>.</span></span>:<span className="layout-art" aria-hidden><i/><i/><i/></span>}
    <RotateCcw className="replay-mark" size={20} aria-hidden/>
  </button><div className="motion-caption"><h3>{title}</h3><span>{description}</span></div></article>;
}
export function MotionLab(){
 const {t}=useLocale();
  return <section id="motion" className="section shell">
    <SectionHead index={t("03 / MOTION & WORKFLOWS","03 / MOTION & ALUR KERJA")} title={t("Design beyond stills","Desain yang bergerak")} description={t("Movement should explain, orient, or delight. Replay original GSAP patterns and choose the right motion for your project.","Gerakan harus menjelaskan, mengarahkan atau memperkaya pengalaman. Putar ulang pola GSAP dan pilih motion yang sesuai proyekmu.")}/>
    <div className="motion-grid">{examples.map(e=><MotionExample key={e.mode} {...e} description={e.mode==="stagger"?t(e.description,"Urutan & hierarki"):e.mode==="mask"?t(e.description,"Tipografi editorial"):t(e.description,"Transisi state")}/>)}</div>
    <div className="motion-link"><ActionLink dark href="/atlas/examples/motion-patterns.html">{t("Play 12 interactive motion patterns","Putar 12 pola motion interaktif")}</ActionLink><ActionLink href="#online">{t("Explore external motion references","Eksplorasi referensi motion eksternal")}</ActionLink><span className="micro">{t("Original WAAPI / JavaScript demos, plus the GSAP examples above.","Demo asli WAAPI / JavaScript, ditambah contoh GSAP di atas.")}</span></div><div className="motion-link"><ActionLink dark href="/atlas/examples/landing-motion.html">{t("Open the interactive landing page demo","Buka demo landing page interaktif")}</ActionLink><span className="micro">{t("Original demo · CSS motion · reduced-motion support","Demo asli · CSS motion · dukungan reduced motion")}</span></div>
    <div className="workflow-strip">
      <article><span className="overline">01 / FIGMA</span><h3>{t("Design natively.","Desain secara native.")}</h3><p>{t("Frames, auto layout, variants and variables. Use an authorized Figma MCP client to create editable design.","Frame, auto layout, variants dan variables. Gunakan Figma MCP yang memiliki izin untuk membuat desain editable.")}</p><a href="https://developers.figma.com/docs/figma-mcp-server/" target="_blank" rel="noreferrer">{t("Figma MCP documentation ↗","Dokumentasi Figma MCP ↗")}</a></article>
      <article><span className="overline">{t("02 / CODE","02 / KODE")}</span><h3>{t("Build a system.","Bangun sistem desain.")}</h3><p>{t("Reuse semantic tokens, component primitives and domain patterns in the project’s existing stack.","Gunakan kembali token semantik, primitive komponen dan pola domain pada stack proyek yang ada.")}</p><a href="https://github.com/rikoarik/design-atlas-skills" target="_blank" rel="noreferrer">{t("Skill documentation ↗","Dokumentasi skill ↗")}</a></article>
      <article><span className="overline">03 / MOTION</span><h3>{t("Move with purpose.","Gerak yang punya tujuan.")}</h3><p>{t("Define triggers, timing, easing, interruption and accessible fallbacks before choosing a tool.","Tentukan trigger, timing, easing, interupsi dan fallback aksesibel sebelum memilih tool.")}</p><a href="#prompts">{t("Create a motion brief ↗","Buat brief motion ↗")}</a></article>
    </div>
  </section>;
}
