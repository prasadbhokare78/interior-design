from datetime import time
from tokenize import String
from fastapi import status
from fastapi.responses import JSONResponse
from typing import Any, Dict, cast
from fastapi.encoders import jsonable_encoder
from sqlalchemy import asc, desc , func , cast , String , text , MetaData , Table , and_ 
from builtins import str
from sqlalchemy.orm import Query
from sqlalchemy import Date


class GlobalConstants:
    pass