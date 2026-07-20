# Steganography (Python)

Simple LSB image steganography demo in Python.

What it is
- A proof-of-concept that embeds one byte per pixel by splitting each payload byte into 3 parts (3,3,2 bits) and storing them in the Red, Green, Blue channel LSBs (OpenCV uses BGR order).

Tech stack
- Python 3.x
- OpenCV (pip package: `opencv-python`)

How to run (Windows cmd / PowerShell)
1. Install Python 3.x and pip if not installed.
2. Install dependency:

```cmd
python -m pip install --upgrade pip
python -m pip install opencv-python
```

3. Run the script (example):

```cmd
python "c:\Users\singh\Downloads\steganography.py"
```

Notes
- The script's `main()` currently uses hardcoded absolute paths; edit `main()` or call `embed()` / `extract()` from an interactive session with your own paths.
- Output uses PNG to avoid lossy compression. Use PNG for roundtrip safety.


command for embed :  python steganography.py embed --in "my photo.jpeg" --out "encoded.png" --message "This is my secret message by Shivanshu singh"

command for embed :  python steganography.py extract --in "encoded.png" --length 44

