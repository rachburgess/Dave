# -*- coding: utf-8 -*-
"""Check if homebrew-core formula already exists in user fork."""
import json, urllib.request, sys

def http_get(url):
    req = urllib.request.Request(
        url, 
        headers={
            'Accept': 'application/vnd.github+json',
            'User-Agent': 'Mozilla/5.0 Chrome'
        }
    )
    return urllib.request.urlopen(req).read().decode() or ''

print("Searching for Dave formula in your homebrew-core fork...")

search_url = (
    "https://api.github.com/search/code?q=dave.rb+user%3Arachburgess+"
    "in:path:homebrew-core"
)

try:   
    search_url += "&order=created&per_page=10"  
    resp = http_get(search_url)
    
    data = json.loads(resp)
    results = data.get('items', [])
    
    if results:
        print("\n✅ Found Dave formula in fork!")
        for item in results:
            repo_name = item['repository']['full_name']
            file_path = item['path']
            html_url = item.get('html_url') or item['repository'].get('html_url', '')
            
            print(f"\nRepo: {repo_name}")
            print(f"File: ~/Library/Taps/{repo_name}/Formula/dave.rb")  
            print(f"URL: {html_url} Formula/dave.rb")
            break
    else:
        print("\nNo formula yet - you'll need to create homebrew-core fork first")
        
except Exception as e:
    print(f"\nCould not fetch fork info (requires GitHub auth): {e}")
    print("\nYou can submit Dave manually after creating fork:")
    print("  gh repo create rachburgess/homebrew-core --public --push")
