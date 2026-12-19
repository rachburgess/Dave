#!/usr/bin/env python3
import json, subprocess, os
os.chdir('/Users/rachelburgess/Dave')

# Get existing forks from API
url = "https://api.github.com/users/rachburgess/repos"
from urllib.request import urlopen, Request
req = Request(url, headers={'User-Agent': 'Mozilla'})
data = json.loads(urlopen(req).read().decode())

dave_repos = [r['name'] for r in data if 'dave' in r['name'].lower() or 'homebrew' in r['name'].lower()]
print(f"Dave-related repos: {dave_repos}")

for repo in dave_repos:
    url2 = "https://api.github.com/repos/rachburgess/" + repo
    req2 = Request(url2, headers={'User-Agent': 'Mozilla'})
    resp = json.loads(urlopen(req2).read().decode())
    if resp.get('fork'):
        print(f"✓ User fork exists: {resp['html_url']}")

# If not found, suggest creating via curl/gh