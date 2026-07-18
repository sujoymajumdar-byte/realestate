from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from app.templates import templates  # noqa: registers tojson filter
from app.logging_config import configure_logging
from app.routers import home, listings, contact, blog, about, testimonials, sell, home_valuation, pages, intelligence, communities, newsletter

BASE_DIR = Path(__file__).resolve().parent.parent

configure_logging()

app = FastAPI(title="Madhu Sarkar Real Estate")
app.add_middleware(ProxyHeadersMiddleware, trusted_hosts="*")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

app.include_router(home.router)
app.include_router(listings.router)
app.include_router(contact.router)
app.include_router(blog.router)
app.include_router(about.router)
app.include_router(testimonials.router)
app.include_router(sell.router)
app.include_router(home_valuation.router)
app.include_router(pages.router)
app.include_router(intelligence.router)
app.include_router(communities.router)
app.include_router(newsletter.router)
