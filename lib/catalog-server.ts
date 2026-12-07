import {readFileSync} from "node:fs";
import {join} from "node:path";
import {validateOnline,type OnlineEntry} from "./online-gallery";
import {normalizeReference,sortReferences,type RawReference,type Profile} from "./atlas";
const root=join(process.cwd(),"skills/dexotic-design-atlas/references");
function read<T>(file:string):T{return JSON.parse(readFileSync(join(root,file),"utf8")) as T}
export function readAtlas(){
 const refs=sortReferences(read<{references:RawReference[]}>("catalog.json").references.map(normalizeReference));
 const projects=read<{projects:Profile[]}>("project-profiles.json").projects.map(({id,label})=>({id,label}));
 const styles=read<{styles:Profile[]}>("style-profiles.json").styles.map(({id,label})=>({id,label}));
 const online=validateOnline(read<{entries:OnlineEntry[]}>("online-gallery.json").entries);
 return {refs,projects,styles,online};
}
