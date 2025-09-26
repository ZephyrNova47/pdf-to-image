import os
import requests

url = "http://127.0.0.1:5000/extract"
pdf_path = "/home/trucddx/My repositories/pdf2image/PdfToImage/uploads/C1-B2-TẬP HỢP và CÁC PHÉP TOÁN TRÊN TẬP HỢP-P3-GHÉP GV.pdf"

# Dùng tuple (filename, fileobj, mimetype) giúp server bắt đúng loại file
with open(pdf_path, "rb") as f:
    files = {"file": (os.path.basename(pdf_path), f, "application/pdf")}
    resp = requests.post(url, files=files, timeout=120)

print("Status:", resp.status_code)
print("Content-Type:", resp.headers.get("content-type"))
try:
    print("JSON:", resp.json())
except Exception:
    # In ra nội dung để thấy lỗi Flask (HTML/traceback)
    print("Body (first 800 chars):")
    print(resp.text[:800])
