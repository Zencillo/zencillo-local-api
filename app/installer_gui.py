"""Small Windows UI for the Zencillo Local API service."""
from __future__ import annotations

import subprocess
import sys
import os
import re
import shutil
import urllib.error
import urllib.request
import winreg
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QMessageBox,
    QPushButton, QVBoxLayout, QWidget,
)


SERVICE = "ZencilloLocalApi"
PORT = 8765
INSTALL_ROOT = Path(r"C:\ZencilloSQL\ZencilloLocalApi")


def hidden_process_options() -> dict:
    """Run maintenance commands without opening a console window."""
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = subprocess.SW_HIDE
    return {
        "startupinfo": startup,
        "creationflags": subprocess.CREATE_NO_WINDOW,
    }


def bundle_root() -> Path:
    """Return the bundle embedded in the one-file installer."""
    if root := os.environ.get("ZENCILLO_LOCAL_API_ROOT"):
        return Path(root)
    embedded = Path(getattr(sys, "_MEIPASS", "")) / "bundle"
    if embedded.is_dir():
        return embedded
    current = Path.cwd()
    if (current / "Manage-StationService.ps1").is_file():
        return current
    return Path(sys.argv[0]).resolve().parent


def installer_root() -> Path:
    return Path(sys.executable if getattr(sys, "frozen", False) else sys.argv[0]).resolve().parent


def resource(name: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / "assets" / name


class InstallerWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.root = bundle_root()
        self.installer_root = installer_root()
        self.setWindowTitle("Zencillo Local API")
        self.setWindowIcon(QIcon(str(resource("app_icon.ico"))))
        self.setMinimumWidth(520)

        title = QLabel("Zencillo Local API")
        title.setStyleSheet("font-size: 22px; font-weight: 600;")
        logo = QLabel()
        logo.setPixmap(QPixmap(str(resource("logo.png"))).scaled(
            76, 76, Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        ))
        heading = QHBoxLayout()
        heading.addWidget(logo)
        heading.addWidget(title)
        heading.addStretch()
        self.version = QLabel()
        self.installation = QLabel()
        self.state = QLabel()
        self.credentials = QLabel()
        self.message = QLabel()
        self.message.setWordWrap(True)

        card = QGroupBox("Estado")
        grid = QGridLayout(card)
        for row, (name, value) in enumerate((
            ("Instalación", self.installation),
            ("Estado", self.state),
            ("Credenciales", self.credentials),
        )):
            grid.addWidget(QLabel(name), row, 0)
            grid.addWidget(value, row, 1)

        self.install_button = QPushButton("Instalar e iniciar")
        self.update_button = QPushButton("Actualizar")
        self.start_button = QPushButton("Iniciar")
        self.stop_button = QPushButton("Detener")
        self.uninstall_button = QPushButton("Desinstalar")
        self.open_button = QPushButton("Abrir visor de logs")
        self.install_button.clicked.connect(lambda: self.run_action("SetupSimple"))
        self.update_button.clicked.connect(lambda: self.run_action("Update"))
        self.start_button.clicked.connect(lambda: self.run_action("Start"))
        self.stop_button.clicked.connect(lambda: self.run_action("Stop"))
        self.uninstall_button.clicked.connect(lambda: self.run_action("Uninstall"))
        self.open_button.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(f"http://localhost:{PORT}/adminlogs")))

        buttons = QHBoxLayout()
        for button in (self.install_button, self.update_button, self.start_button, self.stop_button, self.uninstall_button):
            buttons.addWidget(button)
        layout = QVBoxLayout(self)
        layout.addLayout(heading)
        layout.addWidget(self.version)
        layout.addWidget(card)
        layout.addWidget(self.message)
        layout.addLayout(buttons)
        layout.addWidget(self.open_button)
        self.refresh()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(3000)

    def service_state(self) -> str | None:
        result = subprocess.run(
            ["sc.exe", "query", SERVICE],
            capture_output=True, text=True, check=False,
            **hidden_process_options(),
        )
        if result.returncode != 0:
            return None
        return "RUNNING" if "RUNNING" in result.stdout else "DETENIDO"

    def installed_root(self) -> Path | None:
        try:
            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                rf"SYSTEM\CurrentControlSet\Services\{SERVICE}",
            ) as key:
                image_path = str(winreg.QueryValueEx(key, "ImagePath")[0])
        except OSError:
            return None
        match = re.match(r'^"([^"]+)"', image_path)
        executable = match.group(1) if match else image_path.split(maxsplit=1)[0]
        return Path(executable).parent

    def api_version(self) -> str | None:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/versionapi", timeout=1) as response:
                import json
                return str(json.loads(response.read())["version"])
        except (OSError, KeyError, ValueError, urllib.error.URLError):
            return None

    def refresh(self) -> None:
        state = self.service_state()
        service_root = self.installed_root()
        configured = ((service_root or self.installer_root) / "AUTOMATIZACION.security_zen").is_file()
        version = self.api_version()
        self.installation.setText("Instalado" if state else "No instalado")
        self.state.setText("En ejecución" if state == "RUNNING" else (state or "No instalado"))
        self.credentials.setText(
            "Junto al .exe (esta carpeta)"
            if configured
            else "Falta AUTOMATIZACION.security_zen junto al .exe"
        )
        self.version.setText(f"Versión API: {version}" if version else "Versión API: no disponible")
        self.install_button.setEnabled(state is None)
        self.start_button.setEnabled(state == "DETENIDO")
        self.update_button.setEnabled(state is not None)
        self.stop_button.setEnabled(state == "RUNNING")
        self.uninstall_button.setEnabled(state is not None)
        self.open_button.setEnabled(version is not None)

    def run_action(self, action: str) -> None:
        if action == "SetupSimple" and self.service_state() is not None:
            action = "Update"
        self.message.setText("Preparando instalación...")
        QApplication.processEvents()
        service_root = self.installed_root()
        bundle = self.root
        if action == "SetupSimple":
            INSTALL_ROOT.mkdir(parents=True, exist_ok=True)
            shutil.copytree(bundle, INSTALL_ROOT, dirs_exist_ok=True)
            external_security = self.installer_root / "AUTOMATIZACION.security_zen"
            installed_security = INSTALL_ROOT / external_security.name
            if (external_security.is_file() and
                    external_security.resolve() != installed_security.resolve()):
                shutil.copy2(external_security, installed_security)
            action_root = INSTALL_ROOT
            bundle = INSTALL_ROOT
        else:
            action_root = service_root or INSTALL_ROOT
        # El administrador pertenece al paquete embebido. No debe buscarse en
        # la instalación previa, porque esa carpeta puede ser antigua,
        # incompleta o haber sido movida por el técnico.
        script = self.root / "Manage-StationService.ps1"
        if not script.is_file():
            QMessageBox.critical(self, "Zencillo Local API", "No se encontró el administrador del servicio.")
            return
        if action == "Uninstall" and QMessageBox.question(
            self, "Desinstalar", "¿Desea retirar el servicio Local API?"
        ) != QMessageBox.StandardButton.Yes:
            return
        command = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),
            "-Action", action, "-Bundle", str(bundle), "-Apply",
        ]
        self.message.setText("Instalando servicio...")
        QApplication.processEvents()
        try:
            result = subprocess.run(
                command, cwd=self.root, capture_output=True, text=True,
                timeout=90, **hidden_process_options(),
            )
        except subprocess.TimeoutExpired:
            self.message.setText("La acción superó el tiempo de espera. Revise el estado del servicio.")
        else:
            output = "\n".join(
                part.strip() for part in (result.stdout, result.stderr) if part and part.strip()
            )
            safe = re.sub(
                r"(?i)(password|contrase(?:ña|na)|token|authorization|secret)\s*[:=]\s*\S+",
                r"\1=[OCULTO]",
                output,
            )
            self.message.setText(
                "Acción completada."
                if result.returncode == 0
                else f"Error de instalación (código {result.returncode}):\n{safe[-1800:] or 'La acción no pudo completarse.'}"
            )
        self.refresh()


def main() -> int:
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(str(resource("app_icon.ico"))))
    window = InstallerWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
