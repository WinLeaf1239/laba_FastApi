# python -m uvicorn main:app --reload

#python -c "import datetime; from cryptography import x509; from cryptography.x509.oid import NameOID; from cryptography.hazmat.primitives import hashes, serialization; from cryptography.hazmat.primitives.asymmetric import rsa; key = rsa.generate_private_key(65537, 2048); name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'localhost')]); cert = x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(datetime.datetime.now(datetime.timezone.utc)).not_valid_after(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=365)).sign(key, hashes.SHA256()); open('key.pem', 'wb').write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption())); open('cert.pem', 'wb').write(cert.public_bytes(serialization.Encoding.PEM))"

#python -m uvicorn main:app --host 127.0.0.1 --port 8000 --ssl-keyfile=key.pem --ssl-certfile=cert.pem - на открытие через https
from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
import csv
import hashlib
import os
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
from PIL import Image, ImageOps
import time
from datetime import datetime
import uuid
import json


os.makedirs("static/images52", exist_ok=True)

if not os.path.exists("logs.csv"):
    with open("logs.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(["Дата и время", "Пользователь", "Действие", "Путь (URL)"])

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

white_urls = ["/", "/login", "/logout", "/register", "/403"]

@app.middleware("http")
async def check_session_middleware(request: Request, call_next):
    path = request.url.path
    method = request.method
    
    if not path.startswith("/static") and path != "/favicon.ico":
        username = request.session.get("username", "Гость")
        
        action = f"{method} запрос" 
        if path == "/login" and method == "POST": action = "Вход в аккаунт"
        elif path == "/register" and method == "POST": action = "Регистрация"
        elif path == "/logout": action = "Выход из аккаунта"
        elif "/add/" in path: action = "Добавление контента"
        elif "/vote/" in path: action = "Лайк/Дизлайк"
        elif "/delete/" in path: action = "Удаление контента"
        elif "/album/" in path: action = "Просмотр страницы альбома"
        elif path == "/profile": action = "Просмотр профиля"
        elif path == "/main": action = "Просмотр главной страницы"

        date_str = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        with open("logs.csv", "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([date_str, username, action, path])

    if path in white_urls or path.startswith("/static"):
        return await call_next(request)
    
    if not request.session.get("username"):
        return RedirectResponse(url="/403", status_code=303)
        
    return await call_next(request)

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY", "legenda67prosuper"),
    max_age = 600,
    https_only=True
)


@app.get("/", response_class=HTMLResponse)
def main_page(request: Request):
    return templates.TemplateResponse(request=request, name="newreg.html")

@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")

@app.get("/404", response_class=HTMLResponse)
def not_found_page(request: Request):
    return templates.TemplateResponse(request=request, name="404.html")

@app.get("/main", response_class=HTMLResponse)
def home_page(request: Request):
    username = request.session.get("username")
    avatar_url = request.session.get("avatar_url", "")
    status = request.session.get("status")

    if not username:
        return RedirectResponse(url="/login", status_code=303)

    tracks = []
    if os.path.exists("tracks.csv"):
        with open("tracks.csv", "r", newline="", encoding="utf-8") as f:
            tracks = list(csv.DictReader(f))

    albums = []
    if os.path.exists("albums.csv"):
        with open("albums.csv", "r", newline="", encoding="utf-8") as f:
            albums = list(csv.DictReader(f))

    for t in tracks:
        t_likes = json.loads(t.get('likes', '[]') or '[]')
        t_dislikes = json.loads(t.get('dislikes', '[]') or '[]')
        t['likes_count'] = len(t_likes)
        t['dislikes_count'] = len(t_dislikes)
        t['i_liked'] = username in t_likes
        t['i_disliked'] = username in t_dislikes

    for album in albums:
        album_tracks = json.loads(album.get('tracks', '[]'))
        album['tracks_count'] = len(album_tracks)

        a_likes = json.loads(album.get('likes', '[]') or '[]')
        a_dislikes = json.loads(album.get('dislikes', '[]') or '[]')
        album['likes_count'] = len(a_likes)
        album['dislikes_count'] = len(a_dislikes)
        album['i_liked'] = username in a_likes
        album['i_disliked'] = username in a_dislikes

    return templates.TemplateResponse(
        request=request,
        name="main.html",
        context={"username": username,
                 "avatar_url": avatar_url,
                 "status": status,
                 "tracks": tracks,
                 "albums": albums})


@app.get("/add/track", response_class=HTMLResponse)
def add_track_page(request: Request):
    if request.session.get("status") != "ADMIN":
        return RedirectResponse("/404", status_code=303)
    return templates.TemplateResponse(request=request, name="add_track.html")


@app.get("/add/album", response_class=HTMLResponse)
def add_album_page(request: Request):
    if request.session.get("status") != "ADMIN":
        return RedirectResponse("/404", status_code=303)
    return templates.TemplateResponse(request=request, name="add_album.html")

@app.post("/add/track")
def add_track_submit(request: Request,
                     title: str = Form(...),
                     artist: str = Form(...),
                     duration: str = Form(""),
                     year: str = Form(""),
                     cover: UploadFile = File(None)):


    username = request.session["username"]
    cover_url = save_cover(cover, username)
    date = datetime.now().strftime("%d.%m.%Y %H:%M")

    with open("tracks.csv", "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([username, title, artist, duration, year, cover_url, date, "[]", "[]"])

    return RedirectResponse("/main", status_code=303)


@app.post("/add/album")
def add_album_submit(request: Request,
                     title: str = Form(...),
                     artist: str = Form(...),
                     tracks: str = Form("[]"),
                     year: str = Form(""),
                     cover: UploadFile = File(None)):

    username = request.session["username"]
    cover_url = save_cover(cover, username)
    date = datetime.now().strftime("%d.%m.%Y %H:%M")

    with open("albums.csv", "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([username, title, artist, tracks, year, cover_url, date, "[]", "[]"])

    return RedirectResponse("/main", status_code=303)


def save_img(upload_file: UploadFile, username, max_size):

    if upload_file and upload_file.filename:

        image = Image.open(upload_file.file)

        image = ImageOps.fit(image, max_size, method=Image.Resampling.LANCZOS)

        file_location = f"static/images52/{username}.webp"

        image.save(file_location, format="WEBP", quality=100)

        return f"/{file_location}"

    else:
        return ""


def save_cover(upload_file: UploadFile, username: str):
    if not (upload_file and upload_file.filename):
        return ""

    image = Image.open(upload_file.file)
    image = ImageOps.fit(image, (400, 400), method=Image.Resampling.LANCZOS)

    filename = f"{username}_{uuid.uuid4().hex}.webp"
    filepath = f"static/images52/{filename}"
    image.save(filepath, format="WEBP", quality=100)

    return f"/{filepath}" 


@app.post("/register")
def register_user(request: Request,
        username : str = Form(...),
        password : str = Form(...),
        avatar: UploadFile = File(None),
        admin_key : str = Form("")
        ):

    temporary_username = username.strip()

    if len(temporary_username) < 3:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Логин должен содержать минимум 3 символа"}
        )

    if len(password) < 5:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Пароль должен содержать минимум 5 символов"}
        )

    with open(file="users.csv" , mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["username"] == username:
                return templates.TemplateResponse(
                    request=request,
                    name="register.html",
                    context={"error": "Пользователь с таким именем уже существует"}
                )

    hash_admin = hashlib.sha256(admin_key.encode("utf-8")).hexdigest()

    right_answer = hashlib.sha256("Linkin_Park".encode("utf-8")).hexdigest()
    
    if hash_admin == right_answer:
        status = "ADMIN"
    else:
        status = "USER"

    hash_password = hashlib.sha256(password.encode("utf-8")).hexdigest()

    avatar_url = save_img(avatar, username, (300,300))

    request.session["username"] = username
    request.session["password_hash"] = hash_password
    request.session["avatar_url"] = avatar_url
    request.session["status"] = status
    
    with open(file="users.csv", mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([username, hash_password, avatar_url, status])

    return RedirectResponse(url="/main", status_code=303)

@app.post("/login")
def login_user(request: Request,
        username : str = Form(...),
        password : str = Form(...)
        ):

    hash_password = hashlib.sha256(password.encode("utf-8")).hexdigest()

    with open(file='users.csv' , mode = 'r' , newline='', encoding='utf-8') as file:
        read = csv.DictReader(file)
        for row in read:
            if row['username'] == username and row['hash_password'] == hash_password:
                request.session['username'] = username  
                request.session['password_hash'] = hash_password
                request.session['avatar_url'] = row.get('avatar_url', '') 
                request.session["status"] = row.get('status')

                return RedirectResponse(url="/main", status_code=303)

    return templates.TemplateResponse(request=request, name='login.html', context={'error': 'Неверное имя пользователя или пароль'})

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)

@app.exception_handler(404)
async def custom_404_handler(request: Request, exc):
    return templates.TemplateResponse(request=request, name="404.html", status_code=404)

@app.get("/403", response_class=HTMLResponse)
def forbidden_page(request: Request):
    return templates.TemplateResponse(request=request, name="403.html", status_code=403)


@app.post("/delete/track/{track_id}")
def delete_track(request: Request, track_id: int):

    if request.session.get("status") != "ADMIN":
        return RedirectResponse("/404", status_code=303)

    if os.path.exists("tracks.csv"):
        with open("tracks.csv", "r", newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        
        csv_index = track_id + 1
        
        rows.pop(csv_index)
        
        with open("tracks.csv", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(rows)

    return RedirectResponse("/main", status_code=303)


@app.post("/delete/album/{album_id}")
def delete_album(request: Request, album_id: int):

    if request.session.get("status") != "ADMIN":
        return RedirectResponse("/404", status_code=303)

    if os.path.exists("albums.csv"):
        with open("albums.csv", "r", newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        
        csv_index = album_id + 1
        
        rows.pop(csv_index)
        
        with open("albums.csv", "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(rows)

    return RedirectResponse("/main", status_code=303)


@app.post("/vote/track/{track_id}/{action}")
def vote_track(request: Request, track_id: int, action: str):
    username = request.session.get("username")
    
    with open("tracks.csv", "r", newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))

    row = rows[track_id + 1]
    
    while len(row) < 9:
        row.append("[]")

    likes = json.loads(row[7]) if row[7] else []
    dislikes = json.loads(row[8]) if row[8] else []

    if action == "like":
        if username in likes:
            likes.remove(username) 
        else:
            likes.append(username)
            if username in dislikes:
                dislikes.remove(username)
    elif action == "dislike":
        if username in dislikes:
            dislikes.remove(username)
        else:
            dislikes.append(username)
            if username in likes: likes.remove(username)

    row[7] = json.dumps(likes)
    row[8] = json.dumps(dislikes)

    with open("tracks.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)

    return RedirectResponse("/main", status_code=303)


@app.post("/vote/album/{album_id}/{action}")
def vote_album(request: Request, album_id: int, action: str):
    username = request.session.get("username")
    
    with open("albums.csv", "r", newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))

    row = rows[album_id + 1]
    
    while len(row) < 9:
        row.append("[]")

    likes = json.loads(row[7]) if row[7] else []
    dislikes = json.loads(row[8]) if row[8] else []

    if action == "like":
        if username in likes:
            likes.remove(username)
        else:
            likes.append(username)
            if username in dislikes:
                dislikes.remove(username)
    elif action == "dislike":
        if username in dislikes:
            dislikes.remove(username)
        else:
            dislikes.append(username)
            if username in likes: likes.remove(username)

    row[7] = json.dumps(likes)
    row[8] = json.dumps(dislikes)

    with open("albums.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)

    return RedirectResponse("/main", status_code=303)


@app.get("/album/{album_id}", response_class=HTMLResponse)
def album_detail_page(request: Request, album_id: int):
    username = request.session.get("username")
    avatar_url = request.session.get("avatar_url", "")
    status = request.session.get("status")

    if not username:
        return RedirectResponse(url="/login", status_code=303)

    with open("albums.csv", "r", newline="", encoding="utf-8") as f:
        albums = list(csv.DictReader(f))

    if album_id < 0 or album_id >= len(albums):
        return RedirectResponse("/404", status_code=303)

    album = albums[album_id]
    
    try:
        album['tracks_list'] = json.loads(album.get('tracks', '[]'))
    except:
        album['tracks_list'] = []

    total_seconds = 0
    for t in album['tracks_list']:
        dur = t.get('duration', '')
        if ':' in dur:
            try:
                parts = dur.split(':')
                total_seconds += int(parts[0]) * 60 + int(parts[1])
            except ValueError:
                pass
    
    hours = total_seconds // 3600
    mins = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    
    if hours > 0:
        album['total_time'] = f"{hours} ч {mins} мин {secs} сек"
    else:
        album['total_time'] = f"{mins} мин {secs} сек"

    return templates.TemplateResponse(
        request=request,
        name="album_detail.html",
        context={"username": username,
                 "avatar_url": avatar_url,
                 "status": status,
                 "album": album})

@app.get("/profile", response_class=HTMLResponse)
def profile_page(request: Request):
    username = request.session.get("username")
    password_hash = request.session.get("password_hash", "Нет данных")
    avatar_url = request.session.get("avatar_url", "")
    status = request.session.get("status")

    if not username:
        return RedirectResponse(url="/login", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "username": username,
            "password_hash": password_hash,
            "avatar_url": avatar_url,
            "status": status
        }
    )