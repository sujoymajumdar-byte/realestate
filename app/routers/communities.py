from fastapi import APIRouter, Request

from app.templates import templates

router = APIRouter()


# Copy below uses only stable, well-established geographic and civic facts
# (county, freeway, transit, and landmark names). No prices, ratings, rankings,
# or other statistics are stated as fact anywhere in this file — see the
# `market_stats` "pending" tiles and `schools` notes for how unverified figures
# are handled instead. AGENTS.md: "Never invent market statistics... Use
# verified data only."

REGIONS = [
    {
        "name": "Peninsula",
        "slug": "peninsula",
        "overview": (
            "The Peninsula runs along the western shore of the San Francisco Bay between "
            "San Francisco and Silicon Valley, offering tree-lined streets, walkable downtowns, "
            "and quick access to both cities."
        ),
        "cities": ["Burlingame", "San Mateo", "Millbrae"],
        "lifestyle": (
            "Downtown corridors such as Burlingame Avenue and San Mateo's Central Park district "
            "are known for local shops, restaurants, and a mix of Spanish Revival and Craftsman "
            "architecture. Bay-front open space and parkland are minutes away in most communities."
        ),
        "schools": (
            "Each Peninsula city is served by its own public school district, with private school "
            "options throughout the region. Verified school ratings and attendance boundaries will "
            "be added here as they are confirmed."
        ),
        "commute": (
            "The Peninsula is served by the Caltrain corridor and Highways 101 and 280, connecting "
            "to San Francisco to the north and Silicon Valley to the south. San Francisco International "
            "Airport (SFO) sits within the region."
        ),
        "housing": (
            "Housing stock ranges from early-20th-century single-family homes to newer condominiums "
            "and townhomes, with a mix of established neighborhoods and infill development."
        ),
        "market_stats": [
            {"label": "Median Home Price", "value": None},
            {"label": "Median Days on Market", "value": None},
            {"label": "Sale-to-List Ratio", "value": None},
        ],
    },
    {
        "name": "Silicon Valley",
        "slug": "silicon-valley",
        "overview": (
            "Silicon Valley is the heart of the global technology industry, anchored by Palo Alto, "
            "Mountain View, and San Jose, and home to Stanford University and many of the world's "
            "largest technology employers."
        ),
        "cities": ["San Jose", "Palo Alto", "Mountain View"],
        "lifestyle": (
            "The region blends dense innovation hubs with established residential neighborhoods, "
            "offering a wide range of dining, parks, and cultural institutions across its cities."
        ),
        "schools": (
            "Each Silicon Valley city is served by its own public school district, with private school "
            "options throughout the region. Verified school ratings and attendance boundaries will "
            "be added here as they are confirmed."
        ),
        "commute": (
            "Highways 101, 280, and 85, along with Caltrain and VTA light rail, connect Silicon Valley "
            "communities to San Francisco, the Peninsula, and the South Bay."
        ),
        "housing": (
            "Housing ranges from mid-century single-family homes to newer condominiums near transit "
            "and employment centers, with a mix of established and recently built neighborhoods."
        ),
        "market_stats": [
            {"label": "Median Home Price", "value": None},
            {"label": "Median Days on Market", "value": None},
            {"label": "Sale-to-List Ratio", "value": None},
        ],
    },
    {
        "name": "East Bay",
        "slug": "east-bay",
        "overview": (
            "The East Bay spans the eastern shore of the San Francisco Bay, from the urban "
            "neighborhoods of Oakland and Berkeley to the suburban communities of Contra Costa "
            "County, including Walnut Creek."
        ),
        "cities": ["Oakland", "Berkeley", "Walnut Creek"],
        "lifestyle": (
            "The region offers access to the Oakland and Berkeley hills, regional parks, a "
            "well-known food and arts scene, and historic architecture across a range of "
            "neighborhoods."
        ),
        "schools": (
            "Each East Bay city is served by its own public school district, with private school "
            "options throughout the region. Verified school ratings and attendance boundaries will "
            "be added here as they are confirmed."
        ),
        "commute": (
            "BART connects Oakland, Berkeley, and Walnut Creek directly to San Francisco and the "
            "Peninsula, alongside Interstates 80, 580, and 24."
        ),
        "housing": (
            "Housing stock includes early-20th-century Craftsman and Tudor homes in Oakland and "
            "Berkeley, along with newer construction and larger lots further east in Walnut Creek."
        ),
        "market_stats": [
            {"label": "Median Home Price", "value": None},
            {"label": "Median Days on Market", "value": None},
            {"label": "Sale-to-List Ratio", "value": None},
        ],
    },
    {
        "name": "Tri-Valley",
        "slug": "tri-valley",
        "overview": (
            "The Tri-Valley sits east of the Oakland hills across Alameda and Contra Costa "
            "counties, anchored by Pleasanton and Dublin and known for master-planned communities "
            "and a family-oriented pace of life."
        ),
        "cities": ["Pleasanton", "Dublin", "Alamo"],
        "lifestyle": (
            "The region features newer planned developments, extensive trail systems, and downtown "
            "districts such as historic downtown Pleasanton."
        ),
        "schools": (
            "Each Tri-Valley city is served by its own public school district, with private school "
            "options throughout the region. Verified school ratings and attendance boundaries will "
            "be added here as they are confirmed."
        ),
        "commute": (
            "Interstates 580 and 680 run through the Tri-Valley, with BART service into Dublin/"
            "Pleasanton connecting to Oakland and San Francisco."
        ),
        "housing": (
            "Housing includes newer master-planned single-family neighborhoods and townhome "
            "communities, alongside larger-lot properties in areas like Alamo."
        ),
        "market_stats": [
            {"label": "Median Home Price", "value": None},
            {"label": "Median Days on Market", "value": None},
            {"label": "Sale-to-List Ratio", "value": None},
        ],
    },
]


@router.get("/communities")
async def communities(request: Request):
    return templates.TemplateResponse(request, "communities.html", {"regions": REGIONS})
