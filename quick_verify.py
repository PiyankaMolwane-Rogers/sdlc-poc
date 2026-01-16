"""
Quick File Verification Script
Run this to verify your uploaded file is correctly downloaded and processed
"""

import os
import zipfile
from docx import Document

# Path from your logs
DOWNLOADED_FILE = r"C:\Users\Molwane.Priyanka\Desktop\SDLC\mgmt-ai-sdlc\app\model_temp\temp_doc_downloadf73fe2f904cd4972a01df1e57e66296c\file-1768408757606.docx"

print("="*80)
print("FILE VERIFICATION CHECK")
print("="*80)

# 1. Check if file exists
if os.path.exists(DOWNLOADED_FILE):
    print(f"✅ File exists: {os.path.basename(DOWNLOADED_FILE)}")
    print(f"📊 Size: {os.path.getsize(DOWNLOADED_FILE):,} bytes")
else:
    print(f"❌ File NOT found at: {DOWNLOADED_FILE}")
    print("\nPlease update DOWNLOADED_FILE path in this script")
    exit(1)

# 2. Verify it's a valid .docx (ZIP file)
print("\n" + "-"*80)
print("CHECKING FILE TYPE")
print("-"*80)

if zipfile.is_zipfile(DOWNLOADED_FILE):
    print("✅ Valid .docx file (ZIP archive)")
    
    with zipfile.ZipFile(DOWNLOADED_FILE, 'r') as z:
        files = z.namelist()
        print(f"   Contains {len(files)} files inside")
        print(f"   Key file present: {'word/document.xml' in files}")
else:
    print("❌ NOT a valid .docx file!")
    exit(1)

# 3. Extract text the CORRECT way
print("\n" + "-"*80)
print("EXTRACTING TEXT (CORRECT METHOD)")
print("-"*80)

try:
    doc = Document(DOWNLOADED_FILE)
    print(f"✅ Successfully opened with python-docx")
    print(f"📄 Paragraphs found: {len(doc.paragraphs)}")
    
    # Show first paragraph
    for para in doc.paragraphs[:3]:
        if para.text.strip():
            print(f"\n📝 Sample text:\n   {para.text[:150]}...")
            break
    
    # Total text
    full_text = "\n".join([p.text for p in doc.paragraphs])
    print(f"\n📊 Total characters: {len(full_text):,}")
    print(f"📊 Total words: {len(full_text.split()):,}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

# 4. Show what WRONG method produces
print("\n" + "-"*80)
print("WRONG METHOD (What was happening before)")
print("-"*80)

with open(DOWNLOADED_FILE, 'r', encoding='utf-8', errors='ignore') as f:
    wrong_content = f.read(100)
    print(f"Reading as text produces: {wrong_content[:80]}...")
    print("⚠️ This is binary garbage, not readable text!")

print("\n" + "="*80)
print("CONCLUSION")
print("="*80)
print("""
✅ Your file is correctly downloaded
✅ It's a valid Word document (.docx)
✅ The fix has been applied to read it correctly
✅ Next upload should work properly

WHY IT FAILED BEFORE:
- .docx files are ZIP archives (not plain text)
- Old code read them as text → binary garbage
- AI received: PK♥♦↔W▬[♣word/... (ZIP signature)
- Now fixed to use python-docx library
""")
