from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routes import auth_router, health_router, events_router,  web_router, admin_router


from app.db import create_db_and_tables  # ✅ add this

app = FastAPI(title=settings.APP_NAME)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()  # ✅ creates users/refresh_tokens/audit_events

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(events_router)
app.include_router(web_router)
app.include_router(admin_router)



