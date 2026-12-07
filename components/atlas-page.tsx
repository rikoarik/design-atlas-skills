import AtlasSite from "./atlas-site";
import {readAtlas} from "@/lib/catalog-server";
import {structuredData} from "@/lib/seo";
import type {Locale} from "@/lib/i18n";

export function AtlasPage({locale}:{locale:Locale}){
 const data=readAtlas();
 const json=JSON.stringify(structuredData(locale)).replace(/</g,"\\u003c");
 return <><script type="application/ld+json" dangerouslySetInnerHTML={{__html:json}}/><AtlasSite {...data} locale={locale}/></>;
}
