import { cp, mkdir, readFile, rm } from "node:fs/promises";
import { join, resolve } from "node:path";
import sharp from "sharp";

const root = resolve(process.cwd(), "skills/dexotic-design-atlas");
const dest = resolve(process.cwd(), "public/atlas");
const catalog = JSON.parse(await readFile(join(root, "references/catalog.json"), "utf8"));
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
    const source = join(root, ref.local_path);
    await cp(source, join(dest,"images",filename));
    await sharp(source, { pages: 1 })
      .rotate().resize({ width: 720, height: 720, fit: "inside", withoutEnlargement: true })
      .webp({ quality: 83 }).toFile(join(dest,"thumbs",ref.id+".webp"));
  }));
}
await cp(join(root,"assets/gallery.html"),join(dest,"gallery.html"));
await cp(join(root,"assets/icon.svg"),join(dest,"icon.svg"));
await cp(join(root,"assets/examples"),join(dest,"examples"),{recursive:true});
console.log("Atlas: prepared "+catalog.references.length+" source images and thumbnails.");
