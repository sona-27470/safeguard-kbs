"""Optional real-browser smoke test (Playwright + Chromium; not runtime dependencies)."""
import threading
from playwright.sync_api import sync_playwright, expect
from safeguard_app import create_server


def main():
    server = create_server(0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={'width': 1280, 'height': 800})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(f'http://127.0.0.1:{server.server_address[1]}')
            expect(page.get_by_role('heading', name='Explore decisions. Understand the reasoning.')).to_be_visible()
            page.get_by_role('button', name='Build a scenario').click()
            page.get_by_role('button', name='Continue').click()
            expect(page.get_by_role('alert')).to_contain_text('Choose an answer')
            page.get_by_label('A death threat is reported').check()
            page.get_by_role('button',name='Continue').click()
            page.get_by_role('radio', name='Yes').check()
            page.get_by_role('button',name='Back',exact=True).click()
            expect(page.get_by_label('A death threat is reported')).to_be_checked()
            page.get_by_label('None reported').check()
            expect(page.get_by_label('A death threat is reported')).not_to_be_checked()
            page.get_by_role('button',name='Review all blocks').click()
            page.get_by_role('button',name='Run inference').click()
            expect(page.get_by_role('heading',name='Evidence & reasoning')).to_be_visible()
            expect(page.get_by_text('Unknown or unreviewed blocks:',exact=False)).to_be_visible()
            page.get_by_role('button',name='Overview').click()
            page.locator('article.sample').filter(has_text='Priority lock').get_by_role('button').click()
            page.get_by_role('button',name='Run inference').click()
            expect(page.get_by_role('heading',name='Critical (coursework band)')).to_be_visible()
            page.get_by_label('Show proof status').select_option('matched')
            expect(page.locator('#proof-list details')).to_have_count(3)
            page.get_by_role('button',name='Knowledge base').click()
            page.get_by_role('searchbox').fill('R03')
            expect(page.locator('#rule-list details')).to_have_count(1)
            page.get_by_role('button',name='Clear session').click()
            page.get_by_role('button',name='Inference results').click()
            expect(page.get_by_text('Run a fictional scenario to inspect its proof trace.')).to_be_visible()
            page.set_viewport_size({'width':375,'height':800})
            page.get_by_role('button',name='Overview').click()
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), 'Mobile overflow'
            assert not errors, errors
            browser.close()
            print('Browser smoke test passed: validation, navigation, edits, inference, search, clear, mobile.')
    finally:
        server.shutdown(); server.server_close(); thread.join()


if __name__ == '__main__':
    main()
