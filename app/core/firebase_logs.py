"""Upload Capturador log files to the existing Firebase Storage bucket."""
from __future__ import annotations

import json
from threading import Lock
from time import time
import urllib.error
import urllib.parse
import urllib.request


FIREBASE_API_KEY = "AIzaSyA5V9bh8rybkJB_uG3Dws7vG7rAsBHt62o"
FIREBASE_STORAGE_BUCKET = "capturer-mobile.firebasestorage.app"


class FirebaseLogUploadError(RuntimeError):
    pass


class FirebaseLogUploader:
    def __init__(self, *, api_key: str = FIREBASE_API_KEY,
                 bucket: str = FIREBASE_STORAGE_BUCKET, timeout: int = 30) -> None:
        self._api_key = api_key
        self._bucket = bucket
        self._timeout = timeout
        self._id_token = ""
        self._refresh_token = ""
        self._expires_at = 0.0
        self._lock = Lock()

    def upload(self, path: str, content: str) -> None:
        data = content.encode("utf-8")
        with self._lock:
            token = self._token()
            try:
                self._put(path, data, token)
            except urllib.error.HTTPError as error:
                if error.code not in (401, 403):
                    raise FirebaseLogUploadError(f"Firebase Storage respondió HTTP {error.code}.") from None
                self._id_token = ""
                self._expires_at = 0
                try:
                    self._put(path, data, self._token())
                except urllib.error.HTTPError as retry_error:
                    raise FirebaseLogUploadError(
                        f"Firebase Storage respondió HTTP {retry_error.code}."
                    ) from None
            except (OSError, ValueError, urllib.error.URLError):
                raise FirebaseLogUploadError("No fue posible conectar con Firebase Storage.") from None

    def _token(self) -> str:
        if self._id_token and self._expires_at > time() + 60:
            return self._id_token
        if self._refresh_token:
            try:
                payload = self._request_json(
                    f"https://securetoken.googleapis.com/v1/token?key={self._api_key}",
                    urllib.parse.urlencode({
                        "grant_type": "refresh_token",
                        "refresh_token": self._refresh_token,
                    }).encode("ascii"),
                    "application/x-www-form-urlencoded",
                )
                self._id_token = str(payload["id_token"])
                self._refresh_token = str(payload["refresh_token"])
                self._expires_at = time() + int(payload.get("expires_in", 3600))
                return self._id_token
            except (KeyError, TypeError, ValueError, OSError, urllib.error.URLError):
                self._refresh_token = ""
        try:
            payload = self._request_json(
                f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={self._api_key}",
                b'{"returnSecureToken":true}', "application/json",
            )
            self._id_token = str(payload["idToken"])
            self._refresh_token = str(payload["refreshToken"])
            self._expires_at = time() + int(payload.get("expiresIn", 3600))
            return self._id_token
        except (KeyError, TypeError, ValueError, OSError, urllib.error.URLError):
            raise FirebaseLogUploadError("No fue posible autenticar Local API en Firebase.") from None

    def _request_json(self, url: str, data: bytes, content_type: str) -> dict:
        request = urllib.request.Request(
            url, data=data, method="POST", headers={"Content-Type": content_type},
        )
        with urllib.request.urlopen(request, timeout=self._timeout) as response:
            result = json.loads(response.read(1024 * 1024).decode("utf-8"))
        if not isinstance(result, dict):
            raise ValueError()
        return result

    def _put(self, path: str, data: bytes, token: str) -> None:
        name = urllib.parse.quote(path, safe="")
        url = (
            f"https://firebasestorage.googleapis.com/v0/b/{self._bucket}/o"
            f"?uploadType=media&name={name}"
        )
        request = urllib.request.Request(
            url, data=data, method="POST",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json; charset=utf-8",
            },
        )
        with urllib.request.urlopen(request, timeout=self._timeout) as response:
            if response.status not in (200, 201):
                raise FirebaseLogUploadError(
                    f"Firebase Storage respondió HTTP {response.status}."
                )
