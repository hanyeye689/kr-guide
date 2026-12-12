import os
import json
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET

SITE_HOST = "hanyeye689.github.io"
SITE_URL = "https://hanyeye689.github.io/kr-guide"
INDEXNOW_KEY = "c0f681a1eec24e1d85dafdbb7932a584"
BING_API_KEY = "48eba95feb6842d6b6968fbd3c647b0a"
KEY_LOCATION = f"{SITE_URL}/{INDEXNOW_KEY}.txt"

def load_urls_from_sitemap(sitemap_path="dist/sitemap.xml"):
    if not os.path.exists(sitemap_path):
        print("[ERR] 找不到 dist/sitemap.xml，请先运行 build.py")
        return []
    tree = ET.parse(sitemap_path)
    root = tree.getroot()
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [loc.text.strip() for loc in root.findall(".//sm:loc", ns) if loc.text]
    return urls

def push_indexnow(urls):
    payload = {
        "host": SITE_HOST,
        "key": INDEXNOW_KEY,
        "keyLocation": KEY_LOCATION,
        "urlList": urls
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            print(f"[OK] IndexNow 推送成功 (HTTP {resp.status})，共提交 {len(urls)} 个 URL")
    except urllib.error.HTTPError as e:
        print(f"[WARN] IndexNow 返回 HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')}")
    except Exception as e:
        print(f"[ERR] IndexNow 请求失败: {e}")

def push_bing_webmaster_api(urls):
    # 必应站长后台每日额度接口（默认推送前 50 条）
    batch = urls[:50]
    endpoint = f"https://ssl.bing.com/webmaster/api.svc/json/SubmitUrlbatch?apikey={BING_API_KEY}"
    payload = {
        "siteUrl": f"{SITE_URL}/",
        "urlList": batch
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            print(f"[OK] Bing Webmaster API 批量推送成功 (HTTP {resp.status})，共提交 {len(batch)} 个 URL")
    except urllib.error.HTTPError as e:
        print(f"[WARN] Bing API 返回 HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')}")
    except Exception as e:
        print(f"[ERR] Bing API 请求失败: {e}")

if __name__ == "__main__":
    urls = load_urls_from_sitemap()
    if urls:
        print(f"准备推送 {len(urls)} 个链接...")
        push_indexnow(urls)
        push_bing_webmaster_api(urls)