type Env=Record<string,string|undefined>;
export const REPO_URL="https://github.com/rikoarik/design-atlas-skills";
export const SITE_NAME="Dexotic Design Atlas";
function validOrigin(input:string|undefined){
 if(!input)return null;
 try{
  const url=new URL(input);
  if(url.protocol!=="https:"||url.username||url.password||url.pathname!=="/"||url.search||url.hash||!url.hostname.includes(".")||url.hostname==="localhost"||url.hostname.endsWith(".localhost")||url.hostname.endsWith(".example")||url.hostname==="example.com"||/^\d+\.\d+\.\d+\.\d+$/.test(url.hostname))return null;
  return url.origin;
 }catch{return null}
}
export function getSiteConfig(env:Env=process.env){
 const explicit=env.SITE_URL?.trim();
 const production=env.VERCEL_PROJECT_PRODUCTION_URL?.trim();
 const origin=explicit?validOrigin(explicit):validOrigin(production?(production.startsWith("https://")?production:"https://"+production):undefined);
 return {origin,indexable:!!origin&&env.VERCEL_ENV!=="preview"&&env.VERCEL_ENV!=="development"&&env.NODE_ENV!=="development"};
}
export function languageURLs(origin:string){
 return {id:origin+"/",en:origin+"/en/","x-default":origin+"/"};
}
