from pathlib import Path
import json, os, re
from playwright.sync_api import sync_playwright
scope={}
for cell in json.loads(Path('analysis.ipynb').read_text())['cells']:
    if cell['cell_type']=='code':
        exec(''.join(cell['source']),scope)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('ROUTER_CHROMIUM'))
    for width in (375,1366):
        page=browser.new_page(viewport=dict(width=width,height=800))
        page.goto(Path('report.html').resolve().as_uri())
        assert page.locator('.pick').count()==1
        assert f"{scope['r']['selected']['wrong']:,} wrong" in page.inner_text('body')
        assert 'Official ZIP' in page.inner_text('body')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.locator('#junPrecision').inner_text()=='89.99%'
        assert page.locator('#junCoverage').inner_text()=='79.44%'
        page.select_option('#cutoff',label='0.55')
        assert page.locator('#junCoverage').inner_text()=='87.10%'
        assert page.locator('#junPrecision').inner_text()=='87.63%'
        assert 'locked policy remains 0.65' in page.locator('#cutoff-status').inner_text()
        assert page.locator('.pick').count()==1
        page.select_option('#cutoff',label='0.65 (locked policy)')
        assert page.locator('#junWrong').inner_text()=='1,811'
        page.locator('summary').click()
        assert page.locator('details[open]').count()
        print(width,'OK')
    page.goto(Path('interview.html').resolve().as_uri())
    assert len(re.findall(rb'/Type /Page\b',page.pdf(prefer_css_page_size=True)))==1
    print('Interview one page OK')
    browser.close()
