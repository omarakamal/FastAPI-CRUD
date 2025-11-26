
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, Boolean

from sqlalchemy.ext.declarative import declarative_base

from sqlalchemy.orm import sessionmaker, Session

from pydantic import BaseModel
from typing import Optional, List


DATABASE_URL='postgresql+psycopg://fastapi:fastapi@localhost:5432/fastapi_db'


app = FastAPI(title = 'Full App Hopefully')


# database setup

engine = create_engine('sqlite:///users.db', connect_args={'check_same_thread' : False})

SessionLocal = sessionmaker(autocommit=False,autoflush=False, bind=engine)

Base = declarative_base()


class Product(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True )
    name = Column(String(100), nullable=False)
    price = Column(Integer,nullable=False)
    in_stock = Column(Boolean, default=True, nullable=False)


Base.metadata.create_all(engine)


class ProductCreate(BaseModel):
    name:str
    price: int
    in_stock:bool


class ProductResponse(BaseModel):
    id: int
    name:str
    price: int
    in_stock:bool
    
    class Config:
        from_attribute = True


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

get_db()



@app.get('/')
def root():
    return {'message':'Intro to FastAPI, I am a god'}



@app.get('/products/{product_id}',response_model=ProductResponse)
def get_product(product_id : int, db:Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    print(product)
    if not product:
        raise HTTPException(status_code=404, detail='Product not Found')
    return product


@app.post('/products/', response_model=ProductResponse)
def create_product(product: ProductCreate, db:Session = Depends(get_db)):


    new_product = Product(**product.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product
    


# Update
@app.put('/products/{product_id}',response_model=ProductResponse, )
def update_product(product_id: int, product: ProductCreate,db:Session = Depends(get_db)):
    
    db_product = db.query(Product).filter(Product.id == product_id).first()
    
    if not db_product:
        raise HTTPException(status_code=404, detail='Product Not Found')
    
    for field, value in product.model_dump().items():
        setattr(db_product,field, value)
    
    db.commit()
    db.refresh(db_product)
    return db_product


# Delete

@app.delete('/products/{product_id}')
def delete_product(product_id: int, db:Session = Depends(get_db)):

    db_product = db.query(Product).filter(Product.id == product_id).first()

    if not db_product:
        raise HTTPException(status_code=404, detail='Product Not Found')

    db.delete(db_product)
    db.commit()
    db.refresh(db_product)
    return {'message': 'Successfully'}


# get all user
@app.get('/products/',response_model=List[ProductResponse])
def get_products(db:Session = Depends(get_db)):
    return db.query(Product).all()

