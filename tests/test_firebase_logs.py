import json
from unittest.mock import MagicMock, patch

from app.core.firebase_logs import FirebaseLogUploader


def _response(payload=b"{}", status=200):
    response = MagicMock()
    response.status = status
    response.read.return_value = payload
    response.__enter__.return_value = response
    return response


def test_uploader_authenticates_anonymously_and_uploads_content():
    auth = _response(json.dumps({
        "idToken": "token", "refreshToken": "refresh", "expiresIn": "3600",
    }).encode())
    uploaded = _response()

    with patch("app.core.firebase_logs.urllib.request.urlopen", side_effect=[auth, uploaded]) as open_url:
        FirebaseLogUploader(api_key="public-key", bucket="test-bucket").upload(
            "company/station/log.json", '{"ok":true}',
        )

    upload_request = open_url.call_args_list[1].args[0]
    assert "firebasestorage.googleapis.com" in upload_request.full_url
    assert upload_request.headers["Authorization"] == "Bearer token"
    assert upload_request.data == b'{"ok":true}'
