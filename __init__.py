from fastapi import FastAPI
from src.books.routes import api_router
from src.auth.routes import auth_router
from src.reviews.routes import review_router
from src.tags.routes import tag_router


from src.middleware import register_middleware

#from contextlib import asynccontextmanager
#from src.db.main import init_db

'''
# Life-span function : to determine which code to run at the start of 
# our app and which code runs at the end of our app
@asynccontextmanager
# a co-routine that runs throughout the lifespan of our application 
async def life_span(app: FastAPI):
    print(f'Server is starting ...')
    
    # init_db is a coroutine (an async fn) so it needs to be called with await
    await init_db()  
    
    yield                         
    # the code on top runs at the start of app and code below runs at the end.
    
    print(f'Server has been stopped')
'''


version = 'v1'


app = FastAPI(
    version = version,
    title = 'Bookly',
    description= "A Book inventory system"
)


#register_all_errors(app)


register_middleware(app)


app.include_router(api_router, prefix=f'/api/{version}/books', tags=['books'])
app.include_router(auth_router,prefix=f'/api/{version}/auth', tags = ['auth'])
app.include_router(review_router,prefix = f'/api/{version}/review', tags=['review'])
app.include_router(tag_router, prefix=f'/api/{version}/tags', tags=['tags'])


