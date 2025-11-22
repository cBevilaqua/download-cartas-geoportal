import os
from bs4 import BeautifulSoup
import requests
from urllib.parse import urlparse, parse_qs, quote, urljoin, urlencode
import time

BASE_URL = "https://geoportal.lneg.pt"
PAGE_URL = BASE_URL + "/pt/dados_abertos/cartografia_geologica/cgp50k/"
DOWNLOAD_DIRECTORY = "cartas"

response = requests.get(PAGE_URL)
page_html = response.text

soup = BeautifulSoup(page_html, "html.parser")
file_links = soup.select("td a")

def create_directory(name):
	full_path = f"{DOWNLOAD_DIRECTORY}/{name}"
	if not os.path.exists(DOWNLOAD_DIRECTORY):
		os.makedirs(DOWNLOAD_DIRECTORY)
	if not os.path.exists(full_path):
		os.makedirs(full_path)

def download(file_name, url, local_path):
	headers = {
		"User-Agent": "Mozilla/5.0",
		"Referer": "https://geoportal.lneg.pt/pt/dados_abertos/cartografia_geologica/cgp50k/",
		"Accept": "*/*"
	}

	cookies = {
		"_ga": "GA1.1.228051389.1763689097",
		"acceptGDPR": "accept",
		".AspNetCore.Antiforgery.US2Pz-ZmYxA": "CfDJ8BLqkR6_COxPsHKtOELFHl0vATtAngW-i-xPWeD_P02yW2agS7tV9NfAzlfAtbgrkt-BmPlvz9QAgmMSdbA-bQbSeESaDbXGTjC9KjMm-UFrsbxN6nkjEhO_8-hnuydJE-o2jktUadw-X7LwvWvgDNY",
		"_ga_TRNBVYSEPT": "GS2.1.s1763692205$o2$g1$t1763692220$j45$l0$h0",
		"OpenDataAuth": "1sObxEUObSCGFDzp7E58BwmYOnE%2BYdCTcllIl0PZbwm6ti%2BhdQxSLrcjbIOLvzkq6SArbIYMmrjtKfev2dvQF%2FssXjVTkFqpLyiq6KnWWkSBEI8lCgLvv2zzH1FNReh7Mz0fiXFA54Q2iLTm%2FXy11GExGGQS6L7Bgn5WyvJwshu7g%2BkJV4ybkuk%2BpY65K%2FBw9LI7yrLcKWaS%2FunZZZOrouJyP579CNeWaku2sOUjbLhlxu3uNys2oC4Y%2FqOc5rcxXoVjiQZk88GaltLf7Q35%2BS76zq3MvQ%2BMHa%2F46FlOGEvmsI9jrHsEzxoUvsd1XS%2F7zPxFH03eZI9QdYmS3vt%2BjPb%2FtR9UM0T5gswTdhuTNQA%3D",
		"correlation": "b650ca02-4055-40c9-973c-c7ae325e72eb",
		"_ga_ZTLBY696KE": "GS2.1.s1763775617$o5$g0$t1763775618$j59$l0$h0"
	}

	r = requests.get(url, headers=headers, cookies=cookies, allow_redirects=True, verify=False)

	data = r.json()

	if (data.get("url")):
		origin_url = data.get("url")
		query = urlparse(origin_url).query
		params = parse_qs(query)

		params2 = {
			"file": params.get("file")[0],   # a string original que você pegou
			"isDownloadList": "true"
		}

		url_final = urljoin(BASE_URL, "/umbraco/surface/downloadsurface/Files") + "?" + urlencode(params2)

		try:
			r2 = requests.get(url_final, headers=headers, cookies=cookies, allow_redirects=True, verify=False)

			file_data = r2.json()
			download_url = f"{BASE_URL}{file_data.get('url').strip()}"

			r3 = requests.get(download_url, headers=headers, cookies=cookies, allow_redirects=True, verify=False)

			if r3.content:
				file_path = local_path + "/" + file_name
				open(file_path, "wb").write(r3.content)

		except requests.exceptions.RequestException as ex:
			print("ex >>> ", ex)

cards = soup.select(".card.card-horizontal.card-horizontal-geography.mb-3.text-left.page")

for card in cards:
	name = card.p.get_text()

	create_directory(name)

	child = card.find("div", class_="float-right")
	if child:
		child2 = child.find("div", class_="dropdown-menu")
		if child2:
			buttons = child2.find_all("button")
			if buttons and len(buttons) > 0:
				for btn in buttons:
					a = btn.find("a")
					if a:
						link_text = a.get_text()
						link_href = a.get("href")

						link_text_trimmed = link_text.strip()
						is_downloadable = "Imagem da folha" in link_text_trimmed or "Notícia explicativa" in link_text_trimmed

						if link_href and is_downloadable:
							full_url = BASE_URL + link_href
							query = urlparse(full_url).query
							params = parse_qs(query)
							filename = params.get("filename", [None])[0]
							local_path = f"{DOWNLOAD_DIRECTORY}/{name}"
							download(filename, full_url, local_path)

	time.sleep(5)
