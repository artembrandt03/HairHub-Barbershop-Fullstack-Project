'''
to setup the configuration of the database and environment variables
'''
import os
import secrets
MINUTES = 60
class Config:
    '''
    environment variables with default values
    '''
    SECRET_KEY = os.environ.get('SECRET_KEY', secrets.token_hex(24))
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'this_is_my_super_secret_key')
    JWT_ACCESS_TOKEN_EXPIRY = 30*MINUTES
    DATABASE_NAME = os.environ.get('DATABASE_NAME','db_final_project_art_byr_hab')
    DATABASE_HOST = os.environ.get('DATABASE_HOST', 'dc303.dawsoncollege.qc.ca')
    DATABASE_USER = os.environ.get('DATABASE_USER','2238126')  # ur student id
    DATABASE_PASSWORD = os.environ.get('DATABASE_PASSWORD', 'dbpass1234') # ur password 
    DATABASE_PORT = os.environ.get('DATABASE_PORT', 5432)
    CACHE_TYPE = "SimpleCache"
    
    '''
    export SECRET_KEY=
    export DATABASE_NAME=
    export DATABASE_HOST="dc303"
    export DATABASE_USER=
    export DATABASE_PASSWORD=
    export DATABASE_PORT=5432
        out=''
        import os
        for k in ['DATABASE_NAME', 'DATABASE_HOST', 'DATABASE_USER']:
            out += f'{os.environ[k]} ; '
    '''

# docker run -e DATABASE_NAME="db_assign_api" -e DATABASE_HOST="dc303" -e DATABASE_USER="" -e DATABASE_PASSWORD="" -e DATABASE_PORT=5432 -p 5020:5020 -d db_assign_api 

# sarah@gmail.com 
# 123456 
# Admin Appoint



# byrontestclient@gmail.com 
# 123456 
# Client

# bobby@gmail.com 
# 123456 
# admin_user

# nasrh@gmail.com
# nasr12234

# habib@gmail.com
# hab123