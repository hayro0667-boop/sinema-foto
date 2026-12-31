# Gercek tarayicida: baslik sigiyor mu, yapay zeka calisiyor mu
import os, sys, struct, zlib
from playwright.sync_api import sync_playwright

def png(path, w, h):
    rows = b''.join(b'\0' + bytes(v for x in range(w) for v in ((x * 3) % 256, (y * 2) % 256, 128)) for y in range(h))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))

png('/tmp/a.png', 160, 200)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 340, 'height': 740})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script('window.Android={save:()=>true,share:()=>true}')
    pg.goto('file://' + os.path.abspath('app/src/main/assets/index.html'))
    pg.set_input_files('#file', '/tmp/a.png')
    pg.wait_for_timeout(3000)
    right = pg.evaluate("document.getElementById('save').getBoundingClientRect().right")
    pg.click('#nav >> text=Pro')
    pg.click('#ai')
    try:
        pg.wait_for_function("/Netle\u015ftirildi|\u00e7al\u0131\u015fmad\u0131/.test(document.getElementById('toast').textContent)", timeout=240000)
    except Exception:
        pass
    msg = pg.inner_text('#toast')
    result = f'kaydet_sag={right} mesaj={msg} hatalar={errs[:3]}'
    ok = right <= 340 and '320\u00d7400' in msg
    print(('::notice::' if ok else '::error::') + result)
    sys.exit(0 if ok else 1)
