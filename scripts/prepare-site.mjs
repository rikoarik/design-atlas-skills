import { cp, mkdir, readFile, rm, writeFile } from "node:fs/promises";
import { join, resolve } from "node:path";
import { createHash } from "node:crypto";
import sharp from "sharp";

const root = resolve(process.cwd(), "skills/dexotic-design-atlas");
const dest = resolve(process.cwd(), "public/atlas");
const catalog = JSON.parse(await readFile(join(root, "references/catalog.json"), "utf8"));
const delivery = JSON.parse(await readFile(join(root,"references/asset-sources.json"),"utf8"));
if(delivery.mode !== "remote-on-demand" || !/^https:\/\/raw\.githubusercontent\.com\/rikoarik\/design-atlas-skills\/[0-9a-f]{40}\/skills\/dexotic-design-atlas\/$/.test(delivery.snapshot_base)) throw Error("Invalid reference snapshot");
function verify(ref, data) {
 if(data.length !== ref.byte_size || createHash("sha256").update(data).digest("hex") !== ref.sha256) throw Error("Checksum mismatch: "+ref.id);
 return data;
}
async function remoteBytes(ref) {
 if(!Number.isInteger(ref.byte_size)||ref.byte_size<1||ref.byte_size>12*1024*1024||!/^[0-9a-f]{64}$/.test(ref.sha256)) throw Error("Invalid image metadata: "+ref.id);
 try { return verify(ref,await readFile(join(root,ref.local_path))); }
 catch(error) { if(error?.code!=="ENOENT") throw error; }
 const urls=[delivery.snapshot_base+ref.local_path,...new Set([ref.downloaded_image_url,ref.image_url].filter(Boolean))];
 const failures=[];
 for(const value of urls){
  try{
   const url=new URL(value);
   if(url.protocol!=="https:"||url.username||url.password||url.port||!(value===delivery.snapshot_base+ref.local_path||url.hostname==="i.pinimg.com")) throw Error("Unapproved source");
   const res=await fetch(url,{redirect:"error",signal:AbortSignal.timeout(25000),headers:{"User-Agent":"DexoticDesignAtlas/2.1","Accept":"image/*"}});
   if(!res.ok||!res.body) throw Error("HTTP "+res.status);
   const reader=res.body.getReader();let length=0;const chunks=[];
   try{
    while(true){const {done,value:chunk}=await reader.read();if(done)break;length+=chunk.length;if(length>ref.byte_size){await reader.cancel();throw Error("Image exceeds expected size");}chunks.push(Buffer.from(chunk));}
   }finally{reader.releaseLock();}
   return verify(ref,Buffer.concat(chunks,length));
  }catch(error){failures.push(String(error));}
 }
 throw Error("Unable to prepare "+ref.id+": "+failures.join("; "));
}
if (!Array.isArray(catalog.references) || !catalog.references.length) throw Error("Empty catalog");
const ids = new Set();
for (const ref of catalog.references) {
  if (!/^[a-z0-9-]+$/.test(ref.id) || ids.has(ref.id) ||
      !/^assets\/images\/[\w.-]+\.(?:jpg|jpeg|png|gif|webp)$/i.test(ref.local_path)) {
    throw Error("Unsafe or duplicate reference: " + ref.id);
  }
  ids.add(ref.id);
}
// Only the generated website asset directory is replaced; source skill is untouched.
await rm(dest, { recursive: true, force: true });
await mkdir(join(dest, "thumbs"), { recursive: true });
await mkdir(join(dest, "images"), { recursive: true });
for (let i=0;i<catalog.references.length;i+=8) {
  await Promise.all(catalog.references.slice(i,i+8).map(async ref => {
    const filename = ref.local_path.split("/").at(-1);
    const source = await remoteBytes(ref);
    await writeFile(join(dest,"images",filename),source);
    await sharp(source, { pages: 1 })
      .rotate().resize({ width: 720, height: 720, fit: "inside", withoutEnlargement: true })
      .webp({ quality: 83 }).toFile(join(dest,"thumbs",ref.id+".webp"));
  }));
}
await cp(join(root,"assets/gallery.html"),join(dest,"gallery.html"));
await cp(join(root,"assets/online-gallery.html"),join(dest,"online-gallery.html"));
await cp(join(root,"assets/icon.svg"),join(dest,"icon.svg"));
await cp(join(root,"assets/examples"),join(dest,"examples"),{recursive:true});
console.log("Atlas: prepared "+catalog.references.length+" source images and thumbnails.");

/* Original share cards; no third-party reference imagery. */
for (const [locale,line,sub] of [
  ["id","Desain yang punya arah.","REFERENSI VISUAL  /  FIGMA  /  KODE  /  MOTION"],
  ["en","Make design intentional.","VISUAL REFERENCES  /  FIGMA  /  CODE  /  MOTION"],
]) {
 const svg='<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><rect width="1200" height="630" fill="#f5f3ed"/><path d="M72 72h30v30H72zm36 0h30v30h-30zm-36 36h30v30H72z" fill="#1d211e"/><rect x="108" y="108" width="30" height="30" fill="#e95332"/><text x="155" y="122" fill="#1d211e" font-family="sans-serif" font-size="38" font-weight="700">dexotic / atlas</text><path d="M72 180H1128" stroke="#c8c8bd"/><text x="72" y="302" fill="#1d211e" font-family="sans-serif" font-size="67" font-weight="700">'+line+'</text><rect x="72" y="358" width="180" height="6" fill="#e95332"/><text x="72" y="430" fill="#555b52" font-family="sans-serif" font-size="23">'+sub+'</text><text x="72" y="560" fill="#1d211e" font-family="sans-serif" font-size="24">DEXOTIC DESIGN ATLAS</text><text x="1128" y="560" text-anchor="end" fill="#1d211e" font-family="sans-serif" font-size="24">AGENT SKILLS</text></svg>';
 await sharp(Buffer.from(svg)).png().toFile(join(dest,"og-"+locale+".png"));
}
