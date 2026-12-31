"""Package the public offline kit from a clean source checkout. No verdict needed."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
from build_web import ROOT, TYPES, build, en_slug
from pack_skill import pack


def files():
    web = ROOT/'web'
    names = ['index.html','en/index.html','en/gallery.html','license.html','en/stage/index.html',
             'stage/index.html','stage/viewer.js','benji-cards.js','art/chairfrog.js',
             'stage/THREE-LICENSE.txt','stage/MESHOPT-LICENSE.txt']
    for i,t in enumerate(TYPES,1):
        key=t['key']
        names += [f'art/{key}.js',f'stage/models/{key}.js',f'stage/models/{key}.webp']
    for name in names:
        yield name,web/name
    for name in ['LICENSE','NOTICE','OFFLINE.md','prompts/web-chat.md','prompts/web-chat.en.md',
                 'prompts/web-chat.txt','prompts/web-chat.en.txt',
                 'LICENSES/CC-BY-NC-4.0.txt','LICENSES/PolyForm-Noncommercial-1.0.0.txt']:
        yield name,ROOT/name


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT.parent/'Cyber-Benji-offline.zip')
    args=parser.parse_args()
    build(ROOT/'web')
    with TemporaryDirectory() as temp:
        skill=Path(temp)/'emperor-type.zip'
        pack(skill)
        with ZipFile(args.out,'w',ZIP_DEFLATED) as archive:
            for name,path in files():
                archive.write(path,name)
            archive.write(skill,skill.name)
    print(args.out)
