"""Regression check: page engagement never requires the waitlist survey.
Run with python3 tests/waitlist_interactions.py against the local preview.
Chat responses are mocked; no live AI requests or waitlist submissions are made.
"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright, expect

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 1800})
        page.on('pageerror', lambda error: print('PAGEERROR:', error))
        page.on('console', lambda message: message.type == 'error' and print('CONSOLE ERROR:', message.text))
        requests = []
        async def chat(route):
            requests.append(route.request.post_data_json)
            await route.fulfill(status=200, content_type='text/event-stream', body='data: {"choices":[{"delta":{"content":"Mock career guidance."}}]}\n\ndata: [DONE]\n\n')
        await page.route('**/functions/v1/career-chat', chat)
        try:
            await page.goto('http://localhost:8080', wait_until='domcontentloaded')
            await expect(page.get_by_role('button', name='Join Waitlist', exact=True)).to_be_visible()
            for title in ['Resume', 'Interview Prep', 'Networking', 'The "Golden Handcuffs" Escape Plan', 'Breaking the Invisible Ceiling', 'Power, Politics, and Influence']:
                await page.get_by_role('heading', name=title, exact=True).click()
                await expect(page.get_by_role('dialog')).to_have_count(0)
            print('PASS: all toolkit and course cards avoid the survey')
            suggestion = "I want to change careers, but I can't afford a pay cut or to start over"
            await page.get_by_role('button', name=suggestion, exact=True).click()
            await expect(page.get_by_text('Mock career guidance.', exact=True)).to_be_visible()
            assert requests[-1]['messages'][-1]['content'] == suggestion
            await expect(page.get_by_role('dialog')).to_have_count(0)
            print('PASS: suggestion sends a chat message without a survey')
            await page.get_by_role('button', name='New chat', exact=True).click()
            await expect(page.get_by_role('button', name=suggestion, exact=True)).to_be_visible()
            await page.get_by_role('textbox').fill('How can I grow my career?')
            await expect(page.get_by_role('dialog')).to_have_count(0)
            await page.get_by_role('button', name='Send message', exact=True).click()
            await expect(page.get_by_text('Mock career guidance.', exact=True)).to_be_visible()
            assert requests[-1]['messages'][-1]['content'] == 'How can I grow my career?'
            await expect(page.get_by_role('dialog')).to_have_count(0)
            print('PASS: typed chat sends directly without a survey')
            await page.get_by_role('button', name='Join Waitlist', exact=True).click()
            await expect(page.get_by_role('dialog', name='Join the Waitlist', exact=True)).to_be_visible()
            print('PASS: explicit Join Waitlist still opens the form')
        except Exception:
            print(await page.locator('body').aria_snapshot())
            await page.screenshot(path=str(Path(__file__).parent / 'failure.png'))
            raise
        finally:
            await browser.close()

asyncio.run(main())
