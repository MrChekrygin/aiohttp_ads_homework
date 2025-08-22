from aiohttp import web
from routes import setup_routes
from db import init_db

async def init_app():
    app = web.Application()
    await init_db()   # инициализация БД
    setup_routes(app)
    return app

if __name__ == "__main__":
    web.run_app(init_app())
