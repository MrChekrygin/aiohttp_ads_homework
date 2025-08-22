from aiohttp import web
from sqlalchemy.future import select
from db import SessionLocal
from models import User, Ad
from auth import hash_password, verify_password, create_token, decode_token

# регистрация пользователя
async def register(request):
    data = await request.json()
    async with SessionLocal() as session:
        user = User(email=data["email"], password_hash=hash_password(data["password"]))
        session.add(user)
        await session.commit()
        return web.json_response({"message": "User registered"})

# логин
async def login(request):
    data = await request.json()
    async with SessionLocal() as session:
        result = await session.execute(select(User).where(User.email == data["email"]))
        user = result.scalar_one_or_none()
        if not user or not verify_password(data["password"], user.password_hash):
            return web.json_response({"error": "Invalid credentials"}, status=401)
        token = create_token(user.id)
        return web.json_response({"token": token})

# получить список объявлений
async def get_ads(request):
    async with SessionLocal() as session:
        result = await session.execute(select(Ad))
        ads = result.scalars().all()
        return web.json_response([{"id": ad.id, "title": ad.title, "owner": ad.owner_id} for ad in ads])

# создать объявление
async def create_ad(request):
    data = await request.json()
    token = request.headers.get("Authorization")
    if not token:
        return web.json_response({"error": "Unauthorized"}, status=401)
    user_data = decode_token(token)

    async with SessionLocal() as session:
        ad = Ad(title=data["title"], description=data.get("description"), owner_id=user_data["user_id"])
        session.add(ad)
        await session.commit()
        return web.json_response({"message": "Ad created", "id": ad.id})

# удалить объявление
async def delete_ad(request):
    ad_id = int(request.match_info["ad_id"])
    token = request.headers.get("Authorization")
    if not token:
        return web.json_response({"error": "Unauthorized"}, status=401)
    user_data = decode_token(token)

    async with SessionLocal() as session:
        result = await session.execute(select(Ad).where(Ad.id == ad_id))
        ad = result.scalar_one_or_none()
        if not ad:
            return web.json_response({"error": "Not found"}, status=404)
        if ad.owner_id != user_data["user_id"]:
            return web.json_response({"error": "Forbidden"}, status=403)

        await session.delete(ad)
        await session.commit()
        return web.json_response({"message": "Ad deleted"})

def setup_routes(app):
    app.router.add_post("/register", register)
    app.router.add_post("/login", login)
    app.router.add_get("/ads", get_ads)
    app.router.add_post("/ads", create_ad)
    app.router.add_delete("/ads/{ad_id}", delete_ad)
