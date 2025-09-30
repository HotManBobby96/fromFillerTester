import threading
import keyboard

# Global flag to signal abort
abort_requested = False

def esc_listener():
	global abort_requested
	keyboard.wait('esc')
	print('\n[Escape detected: aborting after current submission.]')
	abort_requested = True
from selenium import webdriver
from selenium.webdriver.common.by import By
import time
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options


URL = ("https://docs.google.com/forms/d/e/1FAIpQLScypNWCW0ED2WjU2cY7ByiTveEGeTmboNkjxVl_-2UaGnJ6sA/viewform?fbclid=PAZXh0bgNhZW0CMTEAAaeatWCqodeYrIxPA9Yb1NMkN_SVVEziiUMXrEufTqUNJA0Tq4Nl5aIh4J-I7w_aem_acVMW6EiGBk5EWsx7UAJ0w")
INPUT_FILE = 'genz_gossip.txt'


def submit_lines_from_file(input_path: str = INPUT_FILE, url: str = URL, headless: bool = False):
	try:
		with open(input_path, 'r', encoding='utf-8') as fh:
			lines = [l.strip() for l in fh if l.strip()]
	except FileNotFoundError:
		print(f'Input file not found: {input_path}')
		return

	if not lines:
		print('No non-blank lines found in', input_path)
		return

	global abort_requested
	# configure Chrome options (headless optional)
	options = Options()
	if headless:
		try:
			options.add_argument('--headless=new')
		except Exception:
			options.add_argument('--headless')
	options.add_argument('--no-sandbox')
	options.add_argument('--disable-dev-shm-usage')
	options.add_argument('--window-size=1200,900')

	driver = webdriver.Chrome(options=options)
	try:
		for idx, line in enumerate(lines, start=1):
			if abort_requested:
				print(f'Aborting at line {idx} by user request.')
				break
			print(f'[{idx}/{len(lines)}] Submitting: {line[:120]}', flush=True)
			try:
				driver.get(url)
				driver.implicitly_wait(0.5)

				# find text box
				try:
					text_box = driver.find_element(By.CSS_SELECTOR, 'input.whsOnd[jsname="YPqjbf"]')
					text_box.click()
				except Exception:
					print('Text box not found')
					pause = input('Error: Text box not found. Press Enter to continue, or type "esc" to abort: ')
					if pause.strip().lower() == 'esc':
						abort_requested = True
						break
					continue

				try:
					try:
						text_box.clear()
					except Exception:
						pass
					text_box.send_keys(line)
				except Exception as e:
					print('Failed to send keys to textbox:', e)
					pause = input('Error: Failed to send keys. Press Enter to continue, or type "esc" to abort: ')
					if pause.strip().lower() == 'esc':
						abort_requested = True
						break
					continue

				try:
					submit_button = driver.find_element(By.XPATH, '//*[@role="button" and (normalize-space(.)="Submit" or @aria-label="Submit")]')
				except Exception:
					print('Submit button not found; saving diagnostics')
					try:
						driver.save_screenshot(f'diag_submit_{idx}.png')
						with open(f'diag_page_submit_{idx}.html', 'w', encoding='utf-8') as out:
							out.write(driver.page_source)
					except Exception:
						pass
					pause = input('Error: Submit button not found. Press Enter to continue, or type "esc" to abort: ')
					if pause.strip().lower() == 'esc':
						abort_requested = True
						break
					continue

				try:
					submit_button.click()
				except Exception as e:
					print('Failed to click submit button:', e)
					pause = input('Error: Failed to click submit. Press Enter to continue, or type "esc" to abort: ')
					if pause.strip().lower() == 'esc':
						abort_requested = True
						break
					continue

				# brief pause to allow submission to register
				time.sleep(0.7)

			except WebDriverException as e:
				print('WebDriver error during iteration', idx, ':', e)
				pause = input('WebDriver error. Press Enter to continue, or type "esc" to abort: ')
				if pause.strip().lower() == 'esc':
					abort_requested = True
					break

	finally:
		try:
			driver.quit()
		except Exception:
			pass


if __name__ == '__main__':
	# prompt user for URL (default to the current URL) and headless preference
	prompt = input(f'Form URL [{URL}]: ').strip()
	chosen_url = prompt if prompt else URL
	headless_input = input('Run headless? (y/N): ').strip().lower()
	chosen_headless = headless_input in ('y', 'yes')

	# Start Escape key listener in a background thread
	esc_thread = threading.Thread(target=esc_listener, daemon=True)
	esc_thread.start()

	submit_lines_from_file(INPUT_FILE, url=chosen_url, headless=chosen_headless)