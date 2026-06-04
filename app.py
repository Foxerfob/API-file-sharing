import os, time, json, uuid, mimetypes
from flask import Flask, request, send_from_directory, jsonify, make_response, redirect
from werkzeug.utils import secure_filename

from config import STORAGE_DIR, META_FILE, FILE_LIFETIME, ALLOWED_EXTS
from api_tool import load_api

app = Flask(__name__)

os.makedirs(STORAGE_DIR, exist_ok=True)


def load_meta():
    if not os.path.exists(META_FILE): return {}
    with open(META_FILE, 'r') as f: return json.load(f)


def save_meta(meta):
    with open(META_FILE, 'w') as f: json.dump(meta, f, indent=2)


def get_usage(key_name, meta):
    now = time.time()
    valid_files = []
    total_size = 0
    for f in meta.get(key_name, []):
        path = os.path.join(STORAGE_DIR, f['id'])
        if now < f['expires'] and os.path.exists(path):
            valid_files.append(f)
            total_size += f['size']
        elif os.path.exists(path):
            os.remove(path)
    meta[key_name] = valid_files
    return total_size


@app.route('/setkey', methods=['GET'])
def set_key_page():
    return send_from_directory(".", "setkey.html")


@app.route('/setkey', methods=['POST'])
def set_key():
    api_key = request.form.get('api_key', '')
    resp = make_response(redirect("/upload"))
    resp.set_cookie('api_key', api_key, max_age=60*60*24*30)
    return resp


@app.route('/upload', methods=['GET'])
def upload_page():
    api_key = request.cookies.get('api_key', '')
    if api_key:
        return send_from_directory(".", "upload.html")
    else:
        return redirect("/setkey")


@app.route('/upload', methods=['POST'])
def upload():
    api_keys = load_api()
    request_key = request.headers.get('X-API-KEY')
    if not request_key:
        request_key = request.cookies.get('api_key')
        unauthorized_res = make_response(redirect("/setkey"))
        unauthorized_res.set_cookie('api_key', '')
    else:
        unauthorized_res = "Unauthorized", 401

    key = api_keys.get(request_key, None)
    if not key : 
        print("[Unauthorized]")
        return unauthorized_res
    print(f'key: {key["name"]}')
    
    file = request.files.get('file')
    if not file:
        print("[Invalid file]")
        return "Invalid file", 400

    file_id = uuid.uuid4().hex
    if '.' in file.filename:
        ext = file.filename.rsplit('.', 1)[1].lower()
        file_id = f"{file_id}.{ext}"
    
    meta = load_meta()
    current_size = get_usage(key["name"], meta)
    
    file.seek(0, os.SEEK_END); size = file.tell(); file.seek(0)
    print(f"size: {size}B")
    if current_size + size > key["limit"]:
        print("[Quota exceeded]")
        return "Quota exceeded", 403
    
    file.save(os.path.join(STORAGE_DIR, file_id))

    meta[key["name"]].append({
        "id": file_id, 
        "size": size, 
        "expires": time.time() + FILE_LIFETIME
    })
    save_meta(meta)

    print(f"saved: {file_id}")
    return f"https://{request.host}/{file_id}\n"


@app.route('/<file_id>')
def download(file_id):
    path = os.path.join(STORAGE_DIR, file_id)
    if not os.path.exists(path): return "Not found", 404

    ext = file_id.rsplit('.', 1)[1].lower() if '.' in file_id else ''
    
    is_safe = ext in ALLOWED_EXTS
    
    mime, _ = mimetypes.guess_type(file_id)
    return send_from_directory(
        STORAGE_DIR, 
        file_id, 
        mimetype=mime, 
        as_attachment=not is_safe
    )


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
