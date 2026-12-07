import type {MetadataRoute} from "next";
import {getSiteConfig,languageURLs} from "@/lib/site-config";
export const dynamic="force-static";
export default function sitemap():MetadataRoute.Sitemap{
 const {origin,indexable}=getSiteConfig();if(!origin||!indexable)return [];
 const urls=languageURLs(origin);
 return [urls.id,urls.en].map(url=>({url,alternates:{languages:urls}}));
}
