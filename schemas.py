from pydantic import BaseModel

class Post(BaseModel):    #schema derivered from pydantic ,we imported from there
    title: str

    content: str
    published: bool = True