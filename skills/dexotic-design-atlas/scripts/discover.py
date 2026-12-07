#!/usr/bin/env python3
"""Search the external visual and motion index without downloading any media."""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
GROUPS = {
    'pos-fnb': {'dashboard','mobile','commerce'}, 'saas-dashboard': {'dashboard','landing-saas'},
    'portfolio': {'portfolio','landing-saas','3d'}, 'marketing-landing': {'landing-saas','commerce','portfolio','3d'},
    'ecommerce-web': {'commerce'}, 'mobile-commerce': {'mobile','commerce'}, 'mobile-utility': {'mobile','dashboard'},
    'fintech': {'mobile','dashboard','landing-saas'}, 'education-lms': {'dashboard','mobile','landing-saas'},
    'brand-identity': {'branding','portfolio','commerce'}, 'poster-campaign': {'branding'}, 'packaging': {'branding','commerce'},
    'editorial-book': {'branding','portfolio'}, 'illustration': {'portfolio','branding'}, 'motion-ad': {'text','svg','transition','3d','scroll','gallery'},
    'product-3d': {'3d','commerce'}, 'product-industrial': {'commerce','3d'}, 'interior-retail': {'commerce'},
    'architecture': {'3d','portfolio'}, 'fashion-textile': {'branding','commerce'}, 'infographic': {'svg','dashboard'},
    'design-system': {'dashboard','landing-saas','layout','feedback','interaction'}
}
MOTION_GROUPS = {'scroll','text','layout','transition','interaction','feedback','svg','gallery','3d','library'}
PROVIDERS = {
    'Lapa Ninja': {'www.lapa.ninja'}, 'Dribbble': {'dribbble.com'}, 'Behance': {'www.behance.net'},
    'Awwwards': {'www.awwwards.com'}, 'GSAP Demo Hub': {'demos.gsap.com'}, 'GSAP': {'gsap.com'},
    'Motion': {'motion.dev'}, 'Codrops': {'tympanus.net'}, 'Lenis': {'lenis.dev'}, 'Anime.js': {'animejs.com'},
    'Rive': {'rive.app'}, 'LottieFiles': {'lottiefiles.com'}, 'Three.js': {'threejs.org'}, 'MDN': {'developer.mozilla.org'}
}


def valid_url(value, hosts):
    try:
        u=urlsplit(value)
        return u.scheme=='https' and u.hostname in hosts and not u.username and not u.password and u.port in (None,443)
    except (TypeError, ValueError, AttributeError):
        return False


def load(root):
    doc=json.loads((root/'references/online-gallery.json').read_text(encoding='utf-8'))
    rows=doc.get('entries')
    if doc.get('schema_version')!=1 or not isinstance(rows,list) or not rows:
        raise ValueError('Invalid online-gallery schema')
    styles={s['id'] for s in json.loads((root/'references/style-profiles.json').read_text())['styles']}
    ids,urls,previews=set(),set(),set()
    for r in rows:
        key=r['id'];url=r['url'];provider=r['provider']
        if not re.fullmatch(r'(?:web|ui|brand|mot)-[a-z0-9-]+',key) or key in ids or url.rstrip('/') in urls:
            raise ValueError('Invalid or duplicate ID/URL: '+key)
        if provider not in PROVIDERS or not valid_url(url,PROVIDERS[provider]):
            raise ValueError('Invalid source URL: '+key)
        if r['kind'] not in ('design','motion') or not r['title'] or not r['focus'] or not isinstance(r['technologies'],list):
            raise ValueError('Invalid entry: '+key)
        if set(r['style_tags'])-styles:
            raise ValueError('Unrecognized style: '+key)
        if r['evidence']=='thumbnail-reviewed':
            if r['kind']!='design' or not valid_url(r['preview'],{'cdn.lapa.ninja'}) or r['preview'] in previews:
                raise ValueError('Invalid reviewed preview: '+key)
            previews.add(r['preview'])
        elif r['evidence']!='page-metadata' or r['preview'] is not None or r['style_tags']:
            raise ValueError('Unverified visual evidence: '+key)
        ids.add(key);urls.add(url.rstrip('/'))
    return rows


def search(rows,args):
    query=set(re.findall(r'[a-z0-9]+',args.query.casefold()))
    groups=GROUPS.get(args.project,set())
    results=[]
    for r in rows:
        if args.kind!='all' and r['kind']!=args.kind: continue
        if args.group and r['group']!=args.group: continue
        if args.provider and args.provider.casefold()!=r['provider'].casefold(): continue
        if args.tech and not any(args.tech.casefold() in t.casefold() for t in r['technologies']): continue
        if args.style and args.style not in r['style_tags']: continue
        if args.project and r['kind']=='design' and r['group'] not in groups: continue
        if args.project and r['kind']=='motion' and args.project not in ('motion-ad','product-3d','portfolio','marketing-landing','design-system') and r['group'] not in {'interaction','feedback','layout','library'}: continue
        if args.project=='motion-ad' and r['kind']=='motion' and r['group'] not in groups|{'library'}: continue
        if args.ids and r['id'] not in args.ids: continue
        searchable=' '.join([r['id'],r['title'],r['provider'],r['group'],r['focus'],*r['technologies'],*r['style_tags']]).casefold()
        matches=sum(t in searchable for t in query)
        if query and matches==0: continue
        score=10*matches+5*(r['group'] in groups)+2*(r['evidence']=='thumbnail-reviewed')
        results.append((score,r))
    results.sort(key=lambda x:(-x[0],x[1]['id']))
    return [r for _,r in results]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT)
    p.add_argument('--kind',choices=['all','design','motion'],default='all')
    p.add_argument('--project',choices=sorted(GROUPS))
    for key in ['group','provider','tech','style','query']:p.add_argument('--'+key,default='')
    p.add_argument('--ids',nargs='+')
    p.add_argument('--limit',type=int,default=12)
    p.add_argument('--check',action='store_true')
    p.add_argument('--stats',action='store_true')
    args=p.parse_args()
    if not 1<=args.limit<=100:p.error('limit must be 1..100')
    try:
        rows=load(args.root)
        if args.check or args.stats:
            out={'ok':True,'references':len(rows),'by_kind':dict(Counter(r['kind'] for r in rows)),'by_provider':dict(Counter(r['provider'] for r in rows)),'by_evidence':dict(Counter(r['evidence'] for r in rows))}
        else:
            results=search(rows,args)
            if args.ids and not set(args.ids)<={r['id'] for r in rows}:raise ValueError('Unknown online ID')
            out={'total_matches':len(results),'returned':min(len(results),args.limit),'results':results[:args.limit],'next_step':'Open the selected source and inspect the actual screenshot or play the demo. These entries are not SHA-verified cache assets. Do not claim motion was observed from metadata. Check license, platform, accessibility and performance.'}
        print(json.dumps(out,ensure_ascii=False,indent=2));return 0
    except (OSError,ValueError,KeyError,TypeError) as e:
        print('Cannot discover: '+str(e),file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
