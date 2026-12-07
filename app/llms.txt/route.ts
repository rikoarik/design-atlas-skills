import {readAtlas} from "@/lib/catalog-server";
import {getSiteConfig,REPO_URL,SITE_NAME} from "@/lib/site-config";
import {facts} from "@/lib/site-content";
export const dynamic="force-static";
export function GET(){
 const {refs,projects,styles,online}=readAtlas(),{origin}=getSiteConfig();
 const c={onlineDesign:online.filter(r=>r.kind==='design').length,onlineMotion:online.filter(r=>r.kind==='motion').length,count:refs.length,categories:new Set(refs.map(r=>r.category)).size,projects:projects.length,styles:styles.length};
 const links=origin?["- [Bahasa Indonesia]("+origin+"/)","- [English]("+origin+"/en/)"]:[];
 const lines=["# "+SITE_NAME,"","> "+facts(c,"en"),"", "## Capabilities","","- Project and style-based visual reference selection.","- Figma-native, design-to-code, branding, motion and other design workflows.","- Anti-slop quality checks, reusable components and icon selection.","- Browser-local prompt builder; no AI API calls.","- Install globally: npx skills add rikoarik/design-atlas-skills --skill dexotic-design-atlas -g","","## Source and documentation","",...links,"- [Source repository]("+REPO_URL+")","- [Skill instructions]("+REPO_URL+"/blob/main/skills/dexotic-design-atlas/SKILL.md)","- [Figma workflow]("+REPO_URL+"/blob/main/skills/dexotic-design-atlas/references/figma-workflow.md)","- [Landing and motion guidance]("+REPO_URL+"/blob/main/skills/dexotic-design-atlas/references/landing-motion.md)","","## Limitations","","Third-party images are visual references with incompletely verified reuse rights. Figma canvas editing requires a compatible authenticated client and edit permission. Not every AI tool supports Agent Skills.",""];
 return new Response(lines.join("\n"),{headers:{"Content-Type":"text/plain; charset=utf-8"}});
}
