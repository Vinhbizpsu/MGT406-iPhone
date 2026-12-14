import asyncio, json, re
from pathlib import Path
import edge_tts
cards=json.loads(Path('audio-source.json').read_text(encoding='utf-8'))
out=Path('audio');out.mkdir(exist_ok=True)
def clean(t):
    d={'DN':'doanh nghiệp','KD':'kinh doanh','SP':'sản phẩm','sp':'sản phẩm','ĐKKD':'đăng ký kinh doanh','CCCD':'căn cước công dân','TNHH':'trách nhiệm hữu hạn','k':'không','SX':'sản xuất','DV':'dịch vụ','KH':'kế hoạch'}
    t=re.sub(r'(?<!\w)('+'|'.join(d)+r')(?!\w)',lambda m:d[m[0]],t)
    t=re.sub(r'\((small business|franchise fee|loyalty fee|Descriptive|Family|Image|Coined|Initial)\)','',t,flags=re.I)
    t=re.sub(r'\s*\n\s*','. ',t)
    t=re.sub(r'\s*/\s*',' hoặc ',t)
    t=re.sub(r'\s*[&+]\s*',' và ',t)
    return re.sub(r'\s+',' ',t).strip()
async def main():
    for i,(q,a) in enumerate(cards,1):
        for kind,t in [('q',f'Câu {i}. {q}'),('a',f'Đáp án. {a}')]:
            p=out/f'{i}-{kind}.mp3'
            for attempt in range(3):
                try:
                    await edge_tts.Communicate(clean(t),'vi-VN-HoaiMyNeural',rate='-5%').save(str(p))
                    if p.stat().st_size<1000: raise RuntimeError('Empty audio')
                    break
                except Exception:
                    if attempt==2: raise
                    await asyncio.sleep(3)
    assert len(list(out.glob('*.mp3')))==60
    (out/'ready.json').write_text('{"ready":true}')
asyncio.run(main())
