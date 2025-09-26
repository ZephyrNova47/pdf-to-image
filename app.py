from flask import Flask, request, jsonify
from flask_cors import CORS
from extractPDF import ExtractPDF
import os

app = Flask(__name__)

# ✅ Tắt tự động sort key khi jsonify
try:
    # Flask >= 2.3
    app.json.sort_keys = False
    app.json.ensure_ascii = False
except Exception:
    # Flask cũ hơn
    app.config['JSON_SORT_KEYS'] = False
    app.config['JSON_AS_ASCII'] = False
CORS(app)  # Cho phép tất cả domain gọi API

def sort_dict_by_question_number(d: dict) -> dict:
    return dict(
        sorted(
            d.items(),
            key=lambda x: int(x[0].split("_")[1])  # lấy số sau "question_"
        )
    )


@app.route('/extract', methods=['POST'])
def extract_data():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    if file and file.filename.endswith('.pdf'):
        file_path = os.path.join('uploads', file.filename)
        file.save(file_path)

        # Extract data from the PDF
        data = ExtractPDF.extract_pdf(file_path, "")
        
        # Prepare response
        # response = {
        #     # "questions": data.get("questions", {}),
        #     # "answers": data.get("answers", {}),
        #     # "titles": data.get("titles", {}),
        #     "correct_options": data.get("correct_options", {}),
        #     # "explains": data.get("explains", {})
        # }
        # Prepare response (sorted)
        response = {
            "questions": sort_dict_by_question_number(data.get("questions", {})),
            "answers": sort_dict_by_question_number(data.get("answers", {})),
            "titles": sort_dict_by_question_number(data.get("titles", {})),
            "correct_options": sort_dict_by_question_number(data.get("correct_options", {})),
            "explains": sort_dict_by_question_number(data.get("explains", {}))
        }


        return jsonify(response)

    return jsonify({"error": "Invalid file format"}), 400

if __name__ == '__main__':
    if not os.path.exists('uploads'):
        os.makedirs('uploads')
    app.run(host='0.0.0.0', port=5000, debug=True)
# app.py
# import os, re, io, base64, time, uuid
# from glob import glob
# from pathlib import Path
# from flask import Flask, request, jsonify, send_from_directory
# from flask_cors import CORS
# from extractPDF import ExtractPDF

# app = Flask(__name__)
# CORS(app)

# # Gốc chứa tất cả output của các phiên
# OUTPUT_ROOT = Path(__file__).parent / "outputs"
# OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

# # Serve file ảnh qua URL: /outputs/<session_id>/<filename>
# @app.route("/outputs/<session_id>/<path:filename>")
# def serve_output(session_id, filename):
#     session_dir = OUTPUT_ROOT / session_id
#     return send_from_directory(session_dir, filename, mimetype="image/png")

# def _is_data_uri_png(s: str) -> bool:
#     return isinstance(s, str) and s.startswith("data:image")

# def _save_b64_png(b64str: str, out_path: Path):
#     # b64str: "data:image/png;base64,AAAA..."
#     if "," in b64str:
#         b64str = b64str.split(",", 1)[1]
#     out_path.parent.mkdir(parents=True, exist_ok=True)
#     with open(out_path, "wb") as f:
#         f.write(base64.b64decode(b64str))

# def _sanitize(name: str) -> str:
#     # Chuyển key path thành tên file an toàn
#     name = re.sub(r"[^\w\-\.]+", "_", name)
#     return name.strip("_")

# def _dump_images_from_payload_to_dir(payload: dict, out_dir: Path):
#     """
#     Fallback: nếu ExtractPDF không ghi file ảnh mà trả base64 trong payload,
#     hàm này sẽ duyệt payload, gặp base64 thì ghi thành file PNG.
#     Tên file sẽ dựa trên 'đường dẫn key' để bạn vẫn dễ nhận biết.
#     """
#     out = []  # list[(filepath, url)]
#     counter = 0

#     def walk(obj, key_path):
#         nonlocal counter, out
#         if isinstance(obj, dict):
#             for k, v in obj.items():
#                 walk(v, key_path + [str(k)])
#         elif isinstance(obj, list):
#             for i, v in enumerate(obj):
#                 walk(v, key_path + [str(i)])
#         elif isinstance(obj, str) and _is_data_uri_png(obj):
#             counter += 1
#             # Ưu tiên giữ tên gợi nhớ từ key_path (vd: questions_question_10_question_1.png)
#             fname_base = _sanitize("_".join(key_path))
#             if not fname_base:
#                 fname_base = f"image_{counter}"
#             filename = f"{fname_base}.png"
#             out_path = out_dir / filename
#             # Tránh đè file trùng tên
#             i = 1
#             while out_path.exists():
#                 filename = f"{fname_base}_{i}.png"
#                 out_path = out_dir / filename
#                 i += 1
#             _save_b64_png(obj, out_path)
#             out.append(str(out_path.name))

#     walk(payload, [])
#     return out  # danh sách file tên trong out_dir

# @app.route('/extract', methods=['POST'])
# def extract_data():
#     if 'file' not in request.files:
#         return jsonify({"ok": False, "error": "No file provided"}), 400

#     file = request.files['file']
#     if file.filename == '':
#         return jsonify({"ok": False, "error": "No file selected"}), 400

#     if not file.filename.lower().endswith('.pdf'):
#         return jsonify({"ok": False, "error": "Invalid file format"}), 400

#     # Tạo session riêng cho mỗi request
#     session_id = str(int(time.time() * 1000)) + "-" + uuid.uuid4().hex[:6]
#     session_dir = OUTPUT_ROOT / session_id
#     session_dir.mkdir(parents=True, exist_ok=True)

#     # Lưu PDF vào thư mục phiên
#     pdf_path = session_dir / file.filename
#     file.save(pdf_path)

#     try:
#         # GỌI EXTRACT: truyền path_root_output để module ghi ảnh vào đây (nếu có hỗ trợ)
#         data = ExtractPDF.extract_pdf(str(pdf_path), str(session_dir))

#         # Ưu tiên CASE 1: Module đã ghi ảnh vào session_dir
#         pngs = sorted(glob(str(session_dir / "*.png")))
#         if not pngs:
#             # CASE 2 (fallback): module không ghi file => ta tự decode base64 từ payload
#             # Gom những trường có thể chứa ảnh: questions, answers, titles, explains
#             subpayload = {
#                 "questions": data.get("questions", {}),
#                 "answers": data.get("answers", {}),
#                 "titles": data.get("titles", {}),
#                 "explains": data.get("explains", {}),
#             }
#             _dump_images_from_payload_to_dir(subpayload, session_dir)
#             pngs = sorted(glob(str(session_dir / "*.png")))

#         # Chuẩn bị URL trả về
#         images = []
#         for p in pngs:
#             name = os.path.basename(p)
#             url = f"/outputs/{session_id}/{name}"
#             images.append({"filename": name, "url": url})

#         # Bạn vẫn muốn kèm meta không phải ảnh (vd: correct_options, type_flag)
#         resp = {
#             "ok": True,
#             "session_id": session_id,
#             "count": len(images),
#             "images": images,
#             "correct_options": data.get("correct_options", {}),
#             "type_flag": data.get("type_flag", 0),
#         }
#         return jsonify(resp), 200

#     except Exception as e:
#         import traceback
#         return jsonify({"ok": False, "error": str(e), "trace": traceback.format_exc()}), 500

# if __name__ == '__main__':
#     app.run(host='0.0.0.0', port=5000, debug=True)
