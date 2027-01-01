"""Local-only launcher. Keeps its generated key in a private, ignored .env file."""
from pathlib import Path
import secrets, os
import uvicorn
if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    if not os.getenv('SECRET_KEY') and not Path('.env').exists():
        with os.fdopen(os.open('.env',os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'w') as f:
            f.write('SECRET_KEY='+secrets.token_hex(32)+'\n')
    uvicorn.run('app.main:app',host='127.0.0.1',port=8000)
