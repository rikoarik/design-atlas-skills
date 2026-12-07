import type { Metadata } from "next";
import {getSiteConfig,languageURLs,REPO_URL,SITE_NAME} from "./site-config";
import {copy} from "./site-content";
import type {Locale} from "./i18n";

export function pageMetadata(locale:Locale):Metadata{
 const {origin,indexable}=getSiteConfig(),c=copy[locale];
 const urls=origin?languageURLs(origin):null;
 const image="/atlas/og-"+locale+".png";
 return {
  title:c.title,description:c.description,applicationName:SITE_NAME,creator:"Dexotic Design Atlas",
  icons:{icon:"/atlas/icon.svg"},
  ...(origin&&urls?{metadataBase:new URL(origin),alternates:{canonical:urls[locale],languages:urls}}:{}),
  robots:{index:indexable,follow:true,googleBot:{index:indexable,follow:true,"max-image-preview":"large","max-snippet":-1}},
  openGraph:{type:"website",siteName:SITE_NAME,title:c.title,description:c.description,locale:locale==="id"?"id_ID":"en_US",alternateLocale:[locale==="id"?"en_US":"id_ID"],...(urls?{url:urls[locale],images:[{url:image,width:1200,height:630,alt:SITE_NAME}]}:{})},
  twitter:{card:"summary_large_image",title:c.title,description:c.description,...(origin?{images:[image]}:{})},
  ...(process.env.GOOGLE_SITE_VERIFICATION?{verification:{google:process.env.GOOGLE_SITE_VERIFICATION}}:{})
 };
}
export function structuredData(locale:Locale){
 const {origin}=getSiteConfig();
 const urls=origin?languageURLs(origin):null;
 const skill={"@type":"SoftwareSourceCode","@id":REPO_URL+"#skill",name:SITE_NAME,description:copy[locale].description,codeRepository:REPO_URL,programmingLanguage:"Python",runtimePlatform:"Agent Skills-compatible clients",isAccessibleForFree:true};
 const graph:object[]=[skill];
 if(origin&&urls){
  graph.push({"@type":"WebSite","@id":origin+"/#website",url:origin+"/",name:SITE_NAME,inLanguage:["id","en"]});
  graph.push({"@type":"WebPage","@id":urls[locale]+"#webpage",url:urls[locale],name:copy[locale].title,description:copy[locale].description,inLanguage:locale,isPartOf:{"@id":origin+"/#website"},about:{"@id":skill["@id"]}});
 }
 return {"@context":"https://schema.org","@graph":graph};
}
