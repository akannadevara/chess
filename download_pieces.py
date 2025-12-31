import requests
import os

# Create pieces folder if it doesn't exist
os.makedirs('pieces', exist_ok=True)

# URLs for each piece (Wikimedia Commons, public domain)
piece_urls = {
    'white_pawn.png': 'https://upload.wikimedia.org/wikipedia/commons/0/04/Chess_plt60.png',
    'white_knight.png': 'https://upload.wikimedia.org/wikipedia/commons/2/28/Chess_nlt60.png',
    'white_bishop.png': 'https://upload.wikimedia.org/wikipedia/commons/9/9b/Chess_blt60.png',
    'white_rook.png': 'https://upload.wikimedia.org/wikipedia/commons/5/5c/Chess_rlt60.png',
    'white_queen.png': 'https://upload.wikimedia.org/wikipedia/commons/4/49/Chess_qlt60.png',
    'white_king.png': 'https://upload.wikimedia.org/wikipedia/commons/3/3b/Chess_klt60.png',
    'black_pawn.png': 'https://upload.wikimedia.org/wikipedia/commons/c/cd/Chess_pdt60.png',
    'black_knight.png': 'https://upload.wikimedia.org/wikipedia/commons/f/f1/Chess_ndt60.png',
    'black_bishop.png': 'https://upload.wikimedia.org/wikipedia/commons/8/81/Chess_bdt60.png',
    'black_rook.png': 'https://upload.wikimedia.org/wikipedia/commons/a/a0/Chess_rdt60.png',
    'black_queen.png': 'https://upload.wikimedia.org/wikipedia/commons/a/af/Chess_qdt60.png',
    'black_king.png': 'https://upload.wikimedia.org/wikipedia/commons/e/e3/Chess_kdt60.png',
}

# Headers to mimic a browser (bypasses 403)
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

for filename, url in piece_urls.items():
    try:
        response = requests.get(url, headers=headers, stream=True)
        response.raise_for_status()  # Check for errors
        filepath = os.path.join('pieces', filename)
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Downloaded: {filename}")
    except Exception as e:
        print(f"Error downloading {filename}: {e}")

print("\nAll done! Check the 'pieces/' folder. Now run py chess_app.py to play!")