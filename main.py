from fastapi import FastAPI,Response,status,HTTPException, Depends
from fastapi.params import Body
from pydantic import BaseModel
from typing import Optional
from random import randrange 
import psycopg
from psycopg.rows import dict_row # in version 3 realdictcursor replaced by dict_row in rows,so used this,
import time
from . import models 
from .database import engine,get_db
from sqlalchemy.orm import Session
# Creates all database tables defined in models.py
models.Base.metadata.create_all(bind=engine)

app = FastAPI()            #instance of FastAPI and you can it anything other than app also but its easier to adapt now for this work




class Post(BaseModel):
    Title: str

    Content: str
    Published: bool = True
while True:
    try:
        conn = psycopg.connect(host= 'localhost',dbname='FastAPI',user='postgres',password='password123',row_factory=dict_row)    
        cursor = conn.cursor()
        print("Database connection successfull!")
        break
    except Exception as error:
        print("Database connection failed")
        print("Error: ",error) 
        time.sleep(2)   
my_posts = [{"Title": "King of the Darkness","Content": "I am Full of Darkness","id":1},
            {"Title": "I am Iron Man","Content": "And I am a genuis guy","id":2}]

def find_post(id):
    for p in my_posts:
        if(p['id'] == id):
            return p
#method for finding index of array so that we can delete
def find_index_post(id: int):
    for i, p in enumerate(my_posts):
        if p['id'] == id:
            return i       


@app.get("/")
async def root():
    return {"hey there i am learning FastAPI"}

@app.get("/sqlalchemy")
def test_posts(db: Session = Depends(get_db)):
    return {"Status": "success"}

@app.get("/posts")                     #when i do path as same as above root function then fastAPI will 
def get_posts():
    cursor.execute("""SELECT * FROM posts""")
    posts = cursor.fetchall()                       #take that one which comes first and gave response of it in json format to browser 
    return {"data": posts}  #so path and priority of who is first in code matters

@app.post("/posts",status_code=status.HTTP_201_CREATED)
def create_posts(post:Post):             #(payload: dict = Body(...)) directly access it but not good for validation so changed
    cursor.execute("""INSERT INTO posts (title,content,published) VALUES (%s,%s,%s) RETURNING *""",(post.Title,post.Content,post.Published))
    new_post = cursor.fetchone()
    conn.commit()
    return {"data": new_post}

@app.get("/posts/{id}")                 #embedd in url to search specific and {id} it is path parameter we gave here
def get_post(id: int):
    cursor.execute("""SELECT * FROM posts WHERE id = %s """,(str(id),)) # to make str(id) a single tuple we used , after it
    get1_post = cursor.fetchone()
    if not get1_post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"posts with id:{id} was not found")
        #response.status_code = status.HTTP_404_NOT_FOUND     #when we dont define the code then he will go for 200 code or we can use status from fastapi
        #return {'message': f"posts with id:{id} was not found"}  #but its sloppy instead of this we can raise exception of erro 404
      
    return {"post_details": get1_post}


@app.delete("/posts/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int):
    #deleting post
    #find the index in the array of that required Id
    # my_posts.pop(index)
    cursor.execute("""DELETE FROM posts WHERE id = %s returning *""",(str(id),))
    deleted_post = cursor.fetchone()
    conn.commit()
    if deleted_post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"posts with id: {id} doesn't exit")
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@app.put("/posts/{id}")
def update_post(id: int,post: Post):
    cursor.execute("""UPDATE posts SET Title= %s, Content = %s,Published = %s WHERE id = %s RETURNING *""",(post.Title,post.Content,post.Published,(str(id))))
    updated_post = cursor.fetchone()
    conn.commit()
    
    if updated_post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"posts with id: {id} doesn't exit")
    return {"data": updated_post}
