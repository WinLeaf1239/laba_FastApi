# python -m uvicorn main:app --reload

#Я помню, препод говорил: «Забудь про крепкий сон»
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

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

white_urls = ["/", "/login", "/logout", "/register", "/403"]

@app.middleware("http")
async def check_session_middleware(request: Request, call_next):
    path = request.url.path
    
    if path in white_urls or path.startswith("/static"):
        return await call_next(request)
    
    if not request.session.get("username"):
        return RedirectResponse(url="/403", status_code=303)
        
    return await call_next(request)

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY", "legenda67prosuper"),
    max_age = 60,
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


    for a in albums:
        try:
            a_tracks = json.loads(a.get('tracks', '[]'))
            a['tracks_count'] = len(a_tracks)
        except Exception:
            a['tracks_count'] = 0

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

    cover_url = save_cover(cover, request.session["username"])
    date = datetime.now().strftime("%d.%m.%Y %H:%M")

    with open("tracks.csv", "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([
            request.session["username"],title, artist, duration, year, cover_url, date
        ])

    return RedirectResponse("/main", status_code=303)


@app.post("/add/album")
def add_album_submit(request: Request,
                     title: str = Form(...),
                     artist: str = Form(...),
                     tracks: str = Form("[]"),
                     year: str = Form(""),
                     cover: UploadFile = File(None)): 

    if request.session.get("status") != "ADMIN":
        return RedirectResponse("/403", status_code=303)

    cover_url = save_cover(cover, request.session["username"])
    
    date = datetime.now().strftime("%d.%m.%Y %H:%M")
    username = request.session["username"]

    with open("albums.csv", "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([username, title, artist, tracks, year, cover_url, date])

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


