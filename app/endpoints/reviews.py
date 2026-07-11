from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app import models, schemas, database
from app.security import get_current_user
from app.endpoints.shops import update_shop_rating

router = APIRouter()

@router.post("/", response_model=schemas.ReviewOut, status_code=201)
def create_review(
    review: schemas.ReviewCreate,
    shop_id: int = Query(...),
    db: Session = Depends(database.get_db),
    current_user = Depends(get_current_user)  # исправлено
):
    shop = db.query(models.CoffeeShop).filter(models.CoffeeShop.id == shop_id).first()
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    db_review = models.Review(
        shop_id=shop_id,
        user_id=current_user.id,
        rating=review.rating,
        comment=review.comment
    )
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    update_shop_rating(db, shop_id)
    return db_review

@router.get("/{shop_id}", response_model=list[schemas.ReviewOut])
def get_reviews_for_shop(shop_id: int, db: Session = Depends(database.get_db)):
    reviews = db.query(models.Review).filter(models.Review.shop_id == shop_id).order_by(models.Review.created_at.desc()).all()
    return reviews