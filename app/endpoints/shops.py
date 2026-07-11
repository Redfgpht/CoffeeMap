from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from app import models, schemas, database
from app.security import get_current_user
from sqlalchemy import func

router = APIRouter()

def update_shop_rating(db: Session, shop_id: int):
    shop = db.query(models.CoffeeShop).filter(models.CoffeeShop.id == shop_id).first()
    if shop:
        avg = db.query(func.avg(models.Review.rating)).filter(models.Review.shop_id == shop_id).scalar()
        shop.avg_rating = avg or 0.0
        db.commit()

@router.post("/", response_model=schemas.ShopOut, status_code=201)
def create_shop(
    shop: schemas.ShopCreate,
    db: Session = Depends(database.get_db),
    current_user = Depends(get_current_user)  # исправлено
):
    db_shop = models.CoffeeShop(
        name=shop.name,
        address=shop.address,
        lat=shop.lat,
        lon=shop.lon,
        city=shop.city,
        country=shop.country,
        website=shop.website,
        phone=shop.phone,
        description=shop.description,
        working_hours=shop.working_hours,
        created_by=current_user.id
    )
    db.add(db_shop)
    db.commit()
    db.refresh(db_shop)
    return db_shop

@router.get("/", response_model=list[schemas.ShopOut])
def list_shops(
    city: Optional[str] = None,
    country: Optional[str] = None,
    min_rating: Optional[float] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(database.get_db)
):
    query = db.query(models.CoffeeShop)
    if city:
        query = query.filter(models.CoffeeShop.city.ilike(f"%{city}%"))
    if country:
        query = query.filter(models.CoffeeShop.country.ilike(f"%{country}%"))
    if min_rating:
        query = query.filter(models.CoffeeShop.avg_rating >= min_rating)
    return query.offset(skip).limit(limit).all()

@router.get("/nearby", response_model=list[schemas.ShopOut])
def nearby_shops(
    lat: float = Query(..., description="Широта"),
    lon: float = Query(..., description="Долгота"),
    radius_km: float = Query(5.0, description="Радиус в км (приблизительно)"),
    db: Session = Depends(database.get_db)
):
    delta = radius_km / 111.0
    shops = db.query(models.CoffeeShop).filter(
        models.CoffeeShop.lat.between(lat - delta, lat + delta),
        models.CoffeeShop.lon.between(lon - delta, lon + delta)
    ).all()
    from math import radians, sin, cos, sqrt, atan2
    def haversine(lat1, lon1, lat2, lon2):
        R = 6371
        dlat = radians(lat2 - lat1)
        dlon = radians(lon2 - lon1)
        a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        return R * c
    shops = sorted(shops, key=lambda s: haversine(lat, lon, s.lat, s.lon))
    return shops

@router.get("/{shop_id}", response_model=schemas.ShopOut)
def get_shop(shop_id: int, db: Session = Depends(database.get_db)):
    shop = db.query(models.CoffeeShop).filter(models.CoffeeShop.id == shop_id).first()
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    return shop

@router.put("/{shop_id}", response_model=schemas.ShopOut)
def update_shop(
    shop_id: int,
    shop_update: schemas.ShopUpdate,
    db: Session = Depends(database.get_db),
    current_user = Depends(get_current_user)  # исправлено
):
    shop = db.query(models.CoffeeShop).filter(models.CoffeeShop.id == shop_id).first()
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    if shop.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to edit this shop")
    update_data = shop_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(shop, key, value)
    db.commit()
    db.refresh(shop)
    return shop

@router.delete("/{shop_id}", status_code=204)
def delete_shop(
    shop_id: int,
    db: Session = Depends(database.get_db),
    current_user = Depends(get_current_user)  # исправлено
):
    shop = db.query(models.CoffeeShop).filter(models.CoffeeShop.id == shop_id).first()
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    if shop.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    db.delete(shop)
    db.commit()