"use client";
import { create } from "zustand";
import { persist, createJSONStorage } from "zustand/middleware";

type AtlasStore = {
  saved:string[]; selected:string[];
  toggleSaved:(id:string)=>void; toggleSelected:(id:string)=>void; clearSelected:()=>void;
};
function toggle(values:string[],id:string){return values.includes(id)?values.filter(v=>v!==id):[...values,id]}
export const useAtlasStore=create<AtlasStore>()(persist(
  set=>({saved:[],selected:[],toggleSaved:id=>set(s=>({saved:toggle(s.saved,id)})),toggleSelected:id=>set(s=>({selected:toggle(s.selected,id)})),clearSelected:()=>set({selected:[]})}),
  {name:"dexotic-atlas-v2",storage:createJSONStorage(()=>localStorage),skipHydration:true,partialize:s=>({saved:s.saved,selected:s.selected})}
));
