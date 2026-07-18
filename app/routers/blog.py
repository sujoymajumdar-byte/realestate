from fastapi import APIRouter, Request

from app.templates import templates
from app.services.spam import render_timestamp

POSTS = [
    {
        "id": 1,
        "title": "5 Things Every Bay Area Buyer Must Know in 2024",
        "slug": "bay-area-buyer-tips-2024",
        "category": "Buyer Tips",
        "date": "June 10, 2024",
        "image": "https://images.unsplash.com/photo-1560520653-9e0e4c89eb11?w=600&q=80",
        "excerpt": "The Bay Area market remains one of the most competitive in the nation. Here are five strategies seasoned buyers use to win in multiple-offer situations.",
        "read_time": "5 min read",
    },
    {
        "id": 2,
        "title": "Selling Your Home? Avoid These 7 Costly Mistakes",
        "slug": "selling-home-mistakes-to-avoid",
        "category": "Seller Tips",
        "date": "May 28, 2024",
        "image": "https://images.unsplash.com/photo-1560518883-ce09059eeffa?w=600&q=80",
        "excerpt": "Even in a seller's market, poorly executed sales can leave significant money on the table. Learn the most common mistakes and how to avoid them.",
        "read_time": "7 min read",
    },
    {
        "id": 3,
        "title": "The Best Neighborhoods for Families on the Peninsula",
        "slug": "best-peninsula-neighborhoods-families",
        "category": "Neighborhoods",
        "date": "May 15, 2024",
        "image": "https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=600&q=80",
        "excerpt": "From Burlingame to San Mateo, we break down which Peninsula neighborhoods offer the best schools, parks, and community feel for growing families.",
        "read_time": "6 min read",
    },
    {
        "id": 4,
        "title": "Understanding Bay Area Property Taxes in 2024",
        "slug": "bay-area-property-taxes-2024",
        "category": "Finance",
        "date": "April 30, 2024",
        "image": "https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=600&q=80",
        "excerpt": "Proposition 13, supplemental taxes, Mello-Roos — Bay Area property taxes can be complex. This guide breaks down everything you need to know.",
        "read_time": "8 min read",
    },
    {
        "id": 5,
        "title": "Why Silicon Valley Tech Workers Are Moving to Tri-Valley",
        "slug": "tech-workers-moving-to-tri-valley",
        "category": "Market Trends",
        "date": "April 18, 2024",
        "image": "https://images.unsplash.com/photo-1448630360428-65456885c650?w=600&q=80",
        "excerpt": "Remote and hybrid work has created a migration wave from the peninsula to Pleasanton, Dublin, and Livermore. Here's what's driving the trend.",
        "read_time": "5 min read",
    },
    {
        "id": 6,
        "title": "How to Win a Bidding War: Madhu's Proven Strategies",
        "slug": "how-to-win-bidding-war",
        "category": "Buyer Tips",
        "date": "April 5, 2024",
        "image": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=600&q=80",
        "excerpt": "After over 15 years and hundreds of transactions in the Bay Area, I've developed a playbook for winning competitive offers. Here's what actually works.",
        "read_time": "9 min read",
    },
]

router = APIRouter(prefix="/blog")


@router.get("")
async def blog(request: Request):
    return templates.TemplateResponse(
        request, "blog.html", {"posts": POSTS, "form_ts": render_timestamp()}
    )


@router.get("/{slug}")
async def blog_post(request: Request, slug: str):
    post = next((p for p in POSTS if p["slug"] == slug), None)
    related = [p for p in POSTS if p["id"] != (post["id"] if post else 0)][:3]
    return templates.TemplateResponse(
        request, "blog_post.html", {"post": post, "related": related}
    )
