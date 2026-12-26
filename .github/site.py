"""Build the invitation or a notice-only Pages artifact. Does not modify the source."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from shutil import copyfile
import sys
from time import sleep
import os

ROOT=Path(__file__).resolve().parent.parent
END=datetime(2026,12,29,16,0,0,tzinfo=timezone.utc)  # 30 Dec 00:00 Asia/Shanghai


def render(out, now):
    page=(ROOT/'index.html').read_text()
    out.mkdir(exist_ok=False)
    if now >= END:
        first=page.split('<main id="gate">')[0]
        closed=first+"""<main id="gate" data-state="closed">
<small>CLASS VIEWING</small>
<h1>This tour has ended</h1>
<p>The class viewing period ended on 29 December 2026. Thank you for visiting.</p>
</main><script>if(location.hash)history.replaceState(null,'',location.pathname);</script></body></html>"""
        (out/'index.html').write_text(closed.replace('<title>Class invitation</title>','<title>This tour has ended</title>'))
        print('Closed. Only the end notice is in this deployment.')
        return
    if END.strftime('%Y-%m-%dT%H:%M:%SZ') not in page:
        raise RuntimeError('Invitation deadline does not match Pages')
    (out/'a').mkdir()
    for f in ['index.html','tour.bin']+[f'a/{i}.bin' for i in range(194)]:
        copyfile(ROOT/f,out/f)
    print('Open. Encrypted tour until',END.isoformat())


if __name__=='__main__':
    now=datetime.now(timezone.utc)
    if os.environ.get('GITHUB_EVENT_NAME')=='schedule':
        if now<END-timedelta(minutes=10) or now>END+timedelta(days=2):
            print('Outside this class viewing period. No scheduled update.')
            sys.exit(0)
        while now<END:
            sleep((END-now).total_seconds())
            now=datetime.now(timezone.utc)
    render(ROOT/'_site',now)
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'],'a') as log:
            print('ready=yes',file=log)
            print('state='+('closed' if now>=END else 'open'),file=log)
