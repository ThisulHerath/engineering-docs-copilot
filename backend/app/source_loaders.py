from datetime import datetime, timezone
from io import BytesIO

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

from .ingestion import Document

def load_source(source: dict) -> list[Document]:
    source_id = source["source_id"]