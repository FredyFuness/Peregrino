import os
import unicodedata
from datetime import date, datetime
from typing import Literal
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from .data import CHURCHES


class UTF8JSONResponse(JSONResponse):
    media_type = "application/json; charset=utf-8"


class Service(BaseModel):
    model_config = ConfigDict(extra="allow")
    kind: Literal["misa", "confesion", "adoracion", "apertura", "capilla"]
    description: str
    source_url: str
    verified_at: date
    published_at: date | None = None
    valid_from: date | None = None
    valid_until: date | None = None


class Church(BaseModel):
    model_config = ConfigDict(extra="allow")
    id: int
    name: str
    city: str
    department: str
    address: str | None = None
    phone: str | None = None
    verified: bool = False
    schedule_status: str = "pending"
    chapel: bool = False
    source_url: str | None = None
    masses: list[dict] = Field(default_factory=list)
    unconfirmed_masses: list[dict] = Field(default_factory=list)
    opening_hours: list[dict] = Field(default_factory=list)
    services: list[Service] = Field(default_factory=list)


app = FastAPI(default_response_class=UTF8JSONResponse, title="Peregrino API", version="0.2.0")
origins = ["http://localhost:5173", "http://127.0.0.1:5173",
           "https://peregrino.fredyalexanderfunesortiz7.workers.dev"]
origins.extend(value.strip() for value in os.getenv("CORS_ORIGINS", "").split(",")
               if value.strip().startswith(("https://", "http://localhost:")))
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET"],
                   allow_credentials=False, allow_headers=["Accept"])


def normalized(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.casefold())
                   if not unicodedata.combining(c))


@app.get("/health")
def health():
    return {"status": "ok", "service": "peregrino-api"}


@app.get("/api/v1/churches", response_model=list[Church])
def list_churches(search: str = Query(default="", max_length=120),
                  tipo: Literal["misa", "confesion", "adoracion"] | None = None):
    needle = normalized(search.strip())
    today = datetime.now(ZoneInfo("America/El_Salvador")).date().isoformat()
    results = []
    for church in CHURCHES:
        location = " ".join(church.get(key) or "" for key in
                            ("name", "city", "municipality", "department", "address"))
        if needle and needle not in normalized(location):
            continue
        services = [s for s in church.get("services", [])
                    if today <= (s.get("valid_until") or today)]
        if not tipo or any(s["kind"] == tipo for s in services):
            results.append({**church, "services": services})
    return results
