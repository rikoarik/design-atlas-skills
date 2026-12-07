import { readFileSync } from "node:fs";
import { join } from "node:path";
import { normalizeReference, sortReferences, type RawReference, type Profile } from "@/lib/atlas";
import AtlasSite from "@/components/atlas-site";

const root=join(process.cwd(),"skills/dexotic-design-atlas/references");
function read<T>(file:string):T { return JSON.parse(readFileSync(join(root,file),"utf8")) as T; }
export default function Page(){
  const refs=sortReferences(read<{references:RawReference[]}>("catalog.json").references.map(normalizeReference));
  const projects=read<{projects:Profile[]}>("project-profiles.json").projects.map(({id,label})=>({id,label}));
  const styles=read<{styles:Profile[]}>("style-profiles.json").styles.map(({id,label})=>({id,label}));
  return <AtlasSite refs={refs} projects={projects} styles={styles}/>;
}
