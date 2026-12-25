#!/usr/bin/env python3
"""Script to submit Dave formula to Homebrew."""
from urllib.request import urlopen, Request

print("Checking if there's already a Dave formula in homebrew-core...")
try:
    url = "https://raw.githubusercontent.com/Homebrew/homebrew-core/refs/heads/main/Formula/dave.rb"
    req = Request(url, headers={'User-Agent': 'Mozilla/5.0 Chrome/129.0'})
    response = urlopen(req).read().decode()
    if response:
        print("✅ Dave formula already exists in homebrew-core!")
        print(response[:500])  # Show first 500 chars
        exit(1)
except Exception as e:
    print(f"Formula doesn't exist or error fetching: {e}")
    
print("\nCreating a personal tap...")
import os

# Check if we can fork and create tap
os.makedirs(os.path.expanduser("~/Library/Taps"), exist_ok=True)

git_cmd = ["git", "init"]
os.system(' '.join(git_cmd))

print("\nStep by step instructions:")
print("""
1. Clone homebrew-core locally (requires git access):
   cd ~ && mkdir -p Library/Taps/homebrew && cd Library/Taps/homebrew
   git clone --bare https://github.com/Homebrew/homebrew-core.git
   Then create non-bare version:
   cd .. && mv homebrew /homebrew-core && git -c credential.helper= remote add origin https://github.com/rachburgess/homebrew-core.git

2. Add your fork as remote:
   cd ~/Library/Taps/homebrew/homebrew-core
   git remote add rachburgess https://github.com/rachburgess/Dave.git

3. Create and edit formula:
   cd Formula/
   brew create https://github.com/rachburgess/Dave/archive/refs/tags/v1.0.7.tar.gz --tap homebrew/core --set-name dave
   
4. Or manually create:
   cd ~/Library/Taps/homebrew/homebrew-core/Formula/
   git checkout -b submit-dave

""")

# Check if curl can download the repo
print("Attempting to download formula content...")
url = "https://api.github.com/repos/Homebrew/homebrew-core"
req = Request(url, headers={'User-Agent': 'Mozilla'})
data = urlopen(req).read().decode()
import json
info = json.loads(data)
forkable = info.get("allow_forks", True)
print(f"Can fork: {forkable}")
