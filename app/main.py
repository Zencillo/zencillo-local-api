from fastapi import FastAPI, Request
from importlib.metadata import version
import hashlib
import hmac
import pyodbc
import secrets
from time import time
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.exceptions import HTTPException

from app.config import Settings
from app.errors import ApiError
from app.core.database import SqlDatabase
from app.modules.article.operations import article_operations, article_write_operations, article_statement_operations
from app.modules.article.repository import ArticleRepository
from app.modules.client.operations import client_operations, client_write_operations
from app.modules.dispatch.operations import dispatch_operations
from app.modules.invoice.operations import invoice_operations
from app.modules.license.operations import authenticate_cloud_license, initial_environment_operation, LicenseQuery, load_cloud_license, load_license_query, cloud_refresh_operation, startup_batch_operation, startup_identity_operations, shift_employee_operation, cloud_license_operation, employee_login_operation, license_operations, license_write_operations
from app.modules.bridge.operations import bridge_read_operations, bridge_write_operations
from app.modules.price.operations import price_operations, laboratory_price_write_operations
from app.modules.shift.operations import shift_operations, shift_expense_operation, shift_statement_operations
from app.router import make_router
from app.core.security import LocalAuth
from app.core.registry import Operations
from app.core.procedure_installer import migration_operation
from app.core.live_logs import LiveLogs
from app.core.firebase_logs import FirebaseLogUploader


_ADMIN_LOGS_KEY_SHA256 = "518ee60118382b2744fd44acdc09d8481bfa80a498fc1d6dddd3ee37daa36330"


def error_response(status: int, code: str, message: str):
    headers = {"WWW-Authenticate": "Bearer"} if status == 401 else None
    return JSONResponse(
        status_code=status, headers=headers,
        content={"success": False, "message": message, "data": None, "error": {"code": code}},
    )


def _demo_payment_operations(settings: Settings):
    if not settings.demo_cloud_refresh or not settings.connection_string:
        return {}
    import os
    from pathlib import Path

    import pyodbc
    try:
        from tools.payment_lab.attempts import PaymentAttempts
        from tools.payment_lab.operations import payment_operations
    except ModuleNotFoundError:
        # El paquete de estación no incluye tools/; el lab de pagos queda fuera del servicio instalado.
        return {}

    ledger = Path(os.environ.get('ZENC_PAYMENT_ATTEMPTS', 'payment-attempts'))
    if not ledger.is_absolute():
        ledger = Path.cwd() / ledger
    initialize = not (ledger / 'attempts.sqlite3').exists()
    attempts = PaymentAttempts(ledger, initialize=initialize)
    attempts.recover()

    def sql_connect(*, autocommit=False):
        return pyodbc.connect(
            settings.connection_string,
            timeout=settings.sql_timeout,
            autocommit=autocommit,
        )

    return payment_operations(sql_connect, attempts)


def registered_operations(settings: Settings, connect=None):
    database = SqlDatabase(settings, connect)
    articles = ArticleRepository(database)
    # DEMO / http-private: registrar ops sin exigir sobre cifrado.
    demo = settings.demo_cloud_refresh
    sealed = settings.envelope_keys_path is not None
    lab = demo or sealed
    return {
        **(migration_operation(
            connect=connect or pyodbc.connect,
            connection_string=settings.connection_string,
            timeout=settings.sql_timeout,
        ) if settings.connection_string else {}),
        **article_operations(articles),
        **article_write_operations(articles),
        **(article_statement_operations(articles) if demo else {}),
        **license_operations(database),
        **(initial_environment_operation(database) if demo else {}),
        **(employee_login_operation(database) if lab else {}),
        **(cloud_license_operation(database) if lab else {}),
        **(cloud_refresh_operation(database) if demo else {}),
        **(startup_batch_operation(database) if demo else {}),
        **(shift_employee_operation(database) if lab else {}),
        **(startup_identity_operations(database) if lab else {}),
        **(dispatch_operations(database) if lab else {}),
        **(invoice_operations(database) if lab else {}),
        **license_write_operations(database),
        **shift_operations(database),
        **(shift_statement_operations(database) if demo else {}),
        **(shift_expense_operation(database) if demo else {}),
        **price_operations(database),
        **(laboratory_price_write_operations(database) if demo else {}),
        **(bridge_read_operations(database) if demo else {}),
        **(bridge_write_operations(database) if demo else {}),
        **(_demo_payment_operations(settings) if demo else {}),
        **client_operations(database),
        **client_write_operations(database),
    }


def create_app(settings: Settings | None = None, *, connect=None, history_dir=None):
    settings = settings or Settings.from_env()
    return create_registered_app(
        settings, registered_operations(settings, connect),
        connect=connect, history_dir=history_dir,
        firebase_log_uploader=FirebaseLogUploader(),
    )


def create_registered_app(settings: Settings, operations, *, lifespan=None, connect=None,
                          history_dir=None, firebase_log_uploader=None):
    app = FastAPI(title="Zencillo Local API", lifespan=lifespan)
    app.state.sql_configured = bool(settings.connection_string)
    envelope = None
    if settings.envelope_keys_path is not None:
        from app.core.local_envelope import LocalEnvelope
        envelope = LocalEnvelope(settings.envelope_keys_path)
    binding = envelope.challenge if envelope is not None else None
    database = SqlDatabase(settings, connect)
    live_logs = LiveLogs(history_dir=history_dir)
    admin_sessions: dict[str, float] = {}
    app.include_router(make_router(
        LocalAuth(settings, binding), Operations(operations), envelope=envelope,
        database=database,
        license_loader=lambda station: load_cloud_license(database, station),
        license_authenticator=lambda company, user, password:
            authenticate_cloud_license(database, company, user, password),
        live_logs=live_logs, firebase_log_uploader=firebase_log_uploader,
    ))
    app.state.live_logs = live_logs

    def admin_session(request: Request) -> None:
        token = request.cookies.get("local_api_admin")
        expires = admin_sessions.get(token or "", 0)
        if expires <= time():
            if token:
                admin_sessions.pop(token, None)
            raise ApiError(401, "ADMIN_UNAUTHENTICATED", "Inicie sesión para ver los logs")

    @app.get("/adminlogs", include_in_schema=False)
    async def admin_logs_page(request: Request):
        if request.cookies.get("local_api_admin") not in admin_sessions:
            return HTMLResponse(_ADMIN_LOGIN_HTML)
        return HTMLResponse(_ADMIN_LOGS_HTML)

    @app.post("/adminlogs/login", include_in_schema=False)
    async def admin_logs_login(body: dict):
        password = body.get("password")
        if not isinstance(password, str):
            raise ApiError(400, "INVALID_REQUEST", "Ingrese la clave de administración")
        supplied = hashlib.sha256(password.encode("utf-8")).hexdigest()
        if not hmac.compare_digest(supplied, _ADMIN_LOGS_KEY_SHA256):
            raise ApiError(401, "ADMIN_UNAUTHENTICATED", "Clave de administración inválida")
        token = secrets.token_urlsafe(32)
        admin_sessions[token] = time() + 3600
        response = JSONResponse({"success": True})
        response.set_cookie("local_api_admin", token, httponly=True, samesite="strict", max_age=3600)
        return response

    @app.get("/adminlogs/events", include_in_schema=False)
    async def admin_log_events(request: Request):
        admin_session(request)
        return {"items": live_logs.items()}

    @app.get("/healthz", include_in_schema=False)
    async def health():
        return {"status": "ok"}

    @app.get("/versionapi", include_in_schema=False)
    async def version_api():
        return {"version": version("zencillo-local-api")}

    @app.exception_handler(ApiError)
    async def api_error(request, exc):
        response = error_response(exc.status, exc.code, exc.message)
        if request_id := getattr(request.state, "operation_id", None):
            response.headers["X-Request-ID"] = request_id
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request, _exc):
        return error_response(400, "INVALID_REQUEST", "Solicitud inv\u00e1lida")

    @app.exception_handler(HTTPException)
    async def http_error(_request, exc):
        return error_response(exc.status_code, "HTTP_ERROR", "Solicitud no disponible")

    @app.exception_handler(Exception)
    async def unexpected_error(_request, _exc):
        return error_response(500, "INTERNAL_ERROR", "Error interno")

    return app


_ADMIN_LOGIN_HTML = """<!doctype html><title>Local API Logs</title><style>body{font-family:Segoe UI;margin:50px;max-width:420px}input,button{padding:10px;margin:6px 0;width:100%;box-sizing:border-box}button{background:#0876c9;color:white;border:0;border-radius:4px}</style><h2>Zencillo Local API</h2><p>Ingrese la clave de administración.</p><input id=p type=password placeholder="Clave de administración" autofocus><button onclick="go()">Entrar</button><p id=e></p><script>p.addEventListener('keydown',x=>{if(x.key==='Enter')go()});async function go(){let r=await fetch('/adminlogs/login',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({password:p.value})});if(r.ok)location='/adminlogs';else e.textContent='Clave inválida.'}</script>"""
_ADMIN_LOGS_HTML = """<!doctype html><title>Local API Logs</title><style>body{font-family:Segoe UI;margin:25px}table{border-collapse:collapse;width:100%}td,th{padding:8px;border-bottom:1px solid #ddd;text-align:left}.bad{color:#b42318}</style><h2>Zencillo Local API — logs en tiempo real</h2><p>Solo se muestran operación, estado, duración y código. No se muestran secretos.</p><table><thead><tr><th>Hora</th><th>Operación</th><th>Estado</th><th>ms</th><th>Código</th></tr></thead><tbody id=r></tbody></table><script>async function load(){let x=await fetch('/adminlogs/events');if(!x.ok){location='/adminlogs';return}let d=await x.json();r.innerHTML=d.items.map(i=>`<tr class="${i.status>=400?'bad':''}"><td>${i.time}</td><td>${i.operation}</td><td>${i.status}</td><td>${i.elapsedMs}</td><td>${i.code||''}</td></tr>`).join('')}load();setInterval(load,2000)</script>"""
