from fastapi import FastAPI

# ==================================================
# API ROUTERS
# ==================================================

from api.dashboard import router as dashboard_router
from api.demand import router as demand_router
from api.quality import router as quality_router
from api.credit import router as credit_router
from api.ip import router as ip_router
from api.blackout import router as blackout_router
from api.verification import router as verification_router

# Intelligence modules
from api.msme import router as msme_router
from api.inventory import router as inventory_router
from api.schemes import router as schemes_router


# ==================================================
# AwareX Part B Application
# ==================================================

app = FastAPI(
    title="AwareX Part B API",
    description="Digital Growth & Compliance Platform for Rural MSMEs",
    version="1.0.0"
)


# ==================================================
# INFORMATION VERIFICATION
# ==================================================

app.include_router(
    verification_router,
    prefix="/api/verification",
    tags=["Information Verification"]
)


# ==================================================
# DASHBOARD
# ==================================================

app.include_router(
    dashboard_router,
    prefix="/api/dashboard",
    tags=["Dashboard"]
)


# ==================================================
# DEMAND & FORECASTING
# ==================================================

app.include_router(
    demand_router,
    prefix="/api/demand",
    tags=["Demand & Forecasting"]
)


# ==================================================
# INVENTORY INTELLIGENCE
# ==================================================

app.include_router(
    inventory_router,
    prefix="/api/inventory",
    tags=["Inventory Intelligence"]
)


# ==================================================
# QUALITY MONITORING
# ==================================================

app.include_router(
    quality_router,
    prefix="/api/quality",
    tags=["Quality Monitoring"]
)


# ==================================================
# MSME INTELLIGENCE
# ==================================================

app.include_router(
    msme_router,
    prefix="/api/msme",
    tags=["MSME Intelligence"]
)


# ==================================================
# CREDIT & SCHEMES
# ==================================================

app.include_router(
    credit_router,
    prefix="/api/credit",
    tags=["Credit & Schemes"]
)


# ==================================================
# GOVERNMENT SCHEME MATCHING
# ==================================================

app.include_router(
    schemes_router,
    prefix="/api/schemes",
    tags=["Government Scheme Matching"]
)


# ==================================================
# IP & PATENT
# ==================================================

app.include_router(
    ip_router,
    prefix="/api/ip",
    tags=["IP & Patent"]
)


# ==================================================
# THE BLACKOUT
# ==================================================

app.include_router(
    blackout_router,
    prefix="/api/blackout",
    tags=["The Blackout"]
)


# ==================================================
# BASIC HEALTH ENDPOINTS
# ==================================================

@app.get("/")
def root():
    return {
        "project": "AwareX Part B",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }