# python -m uvicorn very_first:app --reload

#Я помню, препод говорил: «Забудь про крепкий сон»

# from fastapi import FastAPI, File, Form, Request, UploadFile
# from fastapi.responses import HTMLResponse, RedirectResponse
# from fastapi.staticfiles import StaticFiles
# from fastapi.templating import Jinja2Templates
# from starlette.middleware.sessions import SessionMiddleware
# import csv
# import hashlib
# import os
# from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
# from PIL import Image
# import time
# from datetime import datetime


os.makedirs("static/images52", exist_ok=True)

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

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


@app.post("/register")
def log(request: Request,
        username : str = Form(...),
        password : str = Form(...),
        avatar: UploadFile = File(None),
        admin_key : str = Form(...)
        ):
    
    print(request)
    print(username)
    print(password)
    print(avatar)
    print(admin_key)

    with open(file="users.csv" , mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["username"] == username:
                return templates.TemplateResponse(
                    request=request,
                    name="register.html",
                    context={"error": "Пользователь с таким именем уже существует"}
                )

    # if admin_key #сравнить по хешу а не в открытую

    hash_password = hashlib.sha256(password.encode("utf-8")).hexdigest()

    avatar_url = save_img(avatar, username, (300,300))
    
    with open(file="users.csv", mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([username, hash_password, avatar_url])



def save_img(upload_file: UploadFile, username, max_size):

    if upload_file and upload_file.filename:

        image = Image.open(upload_file.file)

        image.thumbnail(max_size) 

        file_location = f"static/images52/{username}.webp"

        image.save(file_location, format="WEBP", quality=100)

        return f"/{file_location}"

    else:
        return ""