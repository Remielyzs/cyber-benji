"""Package the standalone Agent skill without the website or art sources."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from build_benji_card import ROOT, LORE


def pack(out):
    files = ['SKILL.md', 'SKILL.en.md', 'LICENSE', 'NOTICE',
             'prompts/web-chat.md', 'prompts/web-chat.en.md',
             'prompts/web-chat.txt', 'prompts/web-chat.en.txt',
             'examples/verdict.sample.json']
    files += ['scripts/'+name+'.py' for name in ('annals','build_benji_card','court','deliver','privacy','scan_sessions','sigils')]
    files += ['assets/court/'+item[1]+'.webp' for item in LORE.values()]
    for directory, glob in [('references','*.md'), ('LICENSES','*.txt')]:
        files += [p.relative_to(ROOT).as_posix() for p in sorted((ROOT/directory).glob(glob))]
    with ZipFile(out,'w',compression=ZIP_DEFLATED,compresslevel=9) as archive:
        for file in files:
            archive.write(ROOT/file,'emperor-type/'+file)
    print(out, out.stat().st_size, 'bytes')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT.parent/'emperor-type.zip')
    pack(parser.parse_args().out)
