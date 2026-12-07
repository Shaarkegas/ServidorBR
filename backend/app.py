import os
import re
import time
import unicodedata

import psycopg
from flask import Flask, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from psycopg.rows import dict_row

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://servidorbr:local-dev-only@localhost:5432/servidorbr")
app = Flask(__name__)
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[os.environ.get("RATE_LIMIT", "120 per minute")],
    storage_uri="memory://",
)

ALLOWED_ORIGINS = {
    origin.strip()
    for origin in os.environ.get("CORS_ORIGINS", "*").split(",")
    if origin.strip()
}

ALLOWED = {"nome", "cargo", "orgao", "uf", "similar", "page", "per_page", "limit"}
VALID_UF = set("AC AL AP AM BA CE DF GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO ES".split())

OPCOES_CACHE = {"data": None, "expires_at": 0.0}
OPCOES_TTL_SECONDS = 3600


@app.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        return ("", 204)


@app.after_request
def add_cors_headers(response):
    origin = request.headers.get("Origin")
    if "*" in ALLOWED_ORIGINS:
        response.headers["Access-Control-Allow-Origin"] = "*"
    elif origin and origin in ALLOWED_ORIGINS:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Vary"] = "Origin"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


def normalize(value):
    value = unicodedata.normalize("NFKD", value)
    return " ".join("".join(ch for ch in value if not unicodedata.combining(ch)).upper().split())


def db():
    conn = psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=10)
    conn.execute("SET LOCAL statement_timeout = '8s'")
    return conn


def infer_situacao(uf, source_file):
    if uf or (source_file and "CARREIRA" in source_file.upper()):
        return "ativo"
    return "aposentado"


def source_details(filename, situacao=None, uf=None):
    situacao = situacao or infer_situacao(uf, filename)
    match = re.fullmatch(
        r"(?:CARREIRA_(\d{2})(\d{4})(?:\.txt|_reduzido\.csv)|APOSENTADOS_(\d{2})(\d{4})_FULL\.csv)",
        filename or "",
        re.IGNORECASE,
    )
    month, year = (match.group(1) or match.group(3), match.group(2) or match.group(4)) if match else (None, None)
    return {
        "arquivo": filename,
        "conjunto": "Carreiras/Cargos" if situacao == "ativo" else "Aposentados",
        "competencia": f"{month}/{year}" if month and 1 <= int(month) <= 12 else None,
    }


def error(code, message, status):
    return jsonify(error={"code": code, "message": message}), status


@app.get("/api/health")
def health():
    try:
        with db() as conn:
            conn.execute("SELECT 1")
        return jsonify(status="ok", database="ok")
    except psycopg.Error:
        return jsonify(error={"code": "DATABASE_UNAVAILABLE", "message": "Banco de dados indisponível."}), 503


@app.get("/api/fontes")
def sources():
    try:
        with db() as conn:
            rows = conn.execute(
                "SELECT DISTINCT source_file, (uf IS NOT NULL) AS has_uf FROM servidores ORDER BY source_file"
            ).fetchall()
        fontes = []
        for row in rows:
            situacao = "ativo" if row["has_uf"] else infer_situacao(None, row["source_file"])
            fontes.append(source_details(row["source_file"], situacao))
        return jsonify(fontes=fontes)
    except psycopg.Error:
        app.logger.exception("Falha ao consultar fontes")
        return error("DATABASE_UNAVAILABLE", "Não foi possível consultar as fontes.", 503)


@app.get("/api/opcoes")
def search_options():
    """Return only real, non-empty cargo and agency values present in the database."""
    now = time.monotonic()
    if OPCOES_CACHE["data"] is not None and now < OPCOES_CACHE["expires_at"]:
        return jsonify(OPCOES_CACHE["data"])

    try:
        with db() as conn:
            conn.execute("SET LOCAL statement_timeout = '25s'")
            cargos = conn.execute(
                "SELECT DISTINCT cargo FROM servidores WHERE cargo IS NOT NULL AND btrim(cargo) <> '' ORDER BY cargo"
            ).fetchall()
            orgaos = conn.execute(
                "SELECT DISTINCT orgao FROM servidores WHERE orgao IS NOT NULL AND btrim(orgao) <> '' ORDER BY orgao"
            ).fetchall()
    except psycopg.Error:
        app.logger.exception("Falha ao carregar opções de busca")
        return error(
            "DATABASE_UNAVAILABLE",
            "Não foi possível carregar os cargos e órgãos disponíveis.",
            503,
        )

    payload = {
        "cargos": [row["cargo"] for row in cargos],
        "orgaos": [row["orgao"] for row in orgaos],
    }
    OPCOES_CACHE["data"] = payload
    OPCOES_CACHE["expires_at"] = now + OPCOES_TTL_SECONDS
    return jsonify(payload)


@app.get("/api/servidores")
def search():
    unknown = set(request.args) - ALLOWED
    if unknown:
        return error("UNKNOWN_PARAMETER", "Parâmetro de busca desconhecido.", 400)
    if "uf" in request.args:
        uf = request.args["uf"].strip().upper()
        if uf not in VALID_UF:
            return error("INVALID_UF", "UF inválida.", 400)
    if "limit" in request.args and "similar" not in request.args:
        return error("INVALID_QUERY", "limit só pode ser usado com similar.", 400)

    def integer(key, default, maximum):
        raw = request.args.get(key, str(default))
        if not re.fullmatch(r"[0-9]+", raw):
            raise ValueError(key)
        value = int(raw)
        if not 1 <= value <= maximum:
            raise ValueError(key)
        return value

    try:
        page = integer("page", 1, 1_000_000)
        per_page = integer("per_page", 25, 100)
        limit = integer("limit", 100, 100)
    except ValueError as exc:
        return error("INVALID_PAGINATION", f"Parâmetro inválido: {exc.args[0]}.", 400)

    filters, params = [], {}
    if "uf" in request.args:
        filters.append("uf = %(uf)s")
        params["uf"] = uf
    for key, column in (("nome", "nome_norm"), ("cargo", "cargo_norm"), ("orgao", "orgao_norm")):
        value = request.args.get(key)
        if value is not None:
            value = normalize(value)
            maximum = 160 if key == "orgao" else 120
            if not value or len(value) > maximum:
                return error("INVALID_QUERY", f"{key} deve ter entre 1 e {maximum} caracteres.", 400)
            if key == "nome":
                filters.append(f"{column} = %({key})s")
                params[key] = value
            else:
                filters.append(f"{column} LIKE %({key})s")
                params[key] = f"%{value}%"
    similar = request.args.get("similar")
    if similar is not None:
        similar = normalize(similar)
        if not 2 <= len(similar) <= 120:
            return error("INVALID_QUERY", "similar deve ter entre 2 e 120 caracteres.", 400)
        params["similar"] = similar.replace("%", "")
        params["pattern"] = f"%{similar}%"
        filters.append("(nome_norm %% %(similar)s OR nome_norm LIKE %(pattern)s)")
    where = " WHERE " + " AND ".join(filters) if filters else ""
    page_size = min(per_page, limit) if similar is not None else per_page
    offset = (page - 1) * page_size
    result_limit = page_size
    if similar is not None:
        result_limit = max(0, min(page_size, limit - offset))
    params.update(limit=result_limit, offset=offset)
    started = time.perf_counter()
    try:
        with db() as conn:
            if similar is not None:
                count_query = (
                    f"SELECT count(*) AS n FROM (SELECT 1 FROM servidores{where} "
                    "LIMIT %(count_limit)s) AS matched"
                )
                params["count_limit"] = limit
            else:
                count_query = f"SELECT count(*) AS n FROM servidores{where}"
            total = conn.execute(count_query, params).fetchone()["n"]
            if similar is not None:
                total = min(total, limit)
            pages = (total + page_size - 1) // page_size
            if total and page > pages:
                return error("INVALID_PAGE", "Página inexistente.", 400)
            order = "similarity(nome_norm, %(similar)s) DESC, nome_norm" if similar is not None else "nome_norm"
            rows = conn.execute(
                f"SELECT id,nome,cargo,orgao,uf,source_file FROM servidores{where} ORDER BY {order} LIMIT %(limit)s OFFSET %(offset)s",
                params,
            ).fetchall()
    except psycopg.errors.QueryCanceled:
        return error("QUERY_TIMEOUT", "A consulta excedeu o tempo limite.", 503)
    except psycopg.Error:
        app.logger.exception("Falha na consulta de servidores")
        return error("DATABASE_UNAVAILABLE", "Não foi possível consultar o banco de dados.", 503)
    for row in rows:
        situacao = infer_situacao(row.get("uf"), row.get("source_file"))
        row["situacao"] = situacao
        row["fonte"] = source_details(row.pop("source_file", None), situacao, row.get("uf"))
    return jsonify(
        data=rows,
        pagination={"page": page, "per_page": page_size, "total": total, "pages": pages},
        query_time_ms=round((time.perf_counter() - started) * 1000, 2),
    )


@app.errorhandler(429)
def too_many(_):
    return error("RATE_LIMITED", "Limite de requisições excedido. Tente novamente em instantes.", 429)


@app.errorhandler(404)
def not_found(_):
    return error("NOT_FOUND", "Rota não encontrada.", 404)


@app.errorhandler(Exception)
def unexpected_error(exc):
    app.logger.exception("Falha inesperada")
    return error("INTERNAL_ERROR", "Não foi possível concluir a solicitação.", 500)
```[cite: 14]