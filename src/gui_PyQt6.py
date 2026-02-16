"""
PyQt6 Interface - Professional, polished graphical interface for recon tool.

Provides a modern, professional GUI using PyQt6 with advanced features.
"""

import sys
import threading
from datetime import datetime
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QCheckBox, QPushButton, QTextEdit, QProgressBar,
    QGroupBox, QGridLayout, QFileDialog, QMessageBox, QComboBox,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QMutex
from PyQt6.QtGui import QFont, QColor, QTextCursor, QIcon

from core import (
    WhoisModule,
    DNSModule,
    SubdomainModule,
    PortScanner,
    ReportGenerator,
)


class ScanWorker(QThread):
    """Worker thread for executing reconnaissance scans."""

    # Signals for thread communication
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    output = pyqtSignal(str)
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, target: str, modules: dict, verbose: bool, report: bool):
        """
        Initialize scan worker.

        Args:
            target: Target domain
            modules: Dictionary of enabled modules
            verbose: Enable verbose output
            report: Generate report
        """
        super().__init__()
        self.target = target
        self.modules = modules
        self.verbose = verbose
        self.report = report
        self.results = {}

    def run(self):
        """Execute reconnaissance scan."""
        try:
            output = f"[*] Starting reconnaissance on {self.target}\n"
            output += f"[*] Start time: {datetime.now().isoformat()}\n"
            output += "=" * 80 + "\n\n"

            self.output.emit(output)

            report = ReportGenerator(self.target) if self.report else None
            modules_count = sum(1 for v in self.modules.values() if v)
            progress_step = 100 // max(modules_count, 1)
            current_progress = 0

            # WHOIS
            if self.modules.get('whois'):
                self.status.emit('Running WHOIS lookup...')
                output = "[+] WHOIS Lookup\n" + "-" * 80 + "\n"
                whois = WhoisModule(self.target, verbose=self.verbose)
                result = whois.lookup()
                output += result + "\n\n"
                self.output.emit(output)

                if report:
                    report.add_module_data('WHOIS', result)

                self.results['whois'] = result
                current_progress += progress_step
                self.progress.emit(min(current_progress, 100))

            # DNS
            if self.modules.get('dns'):
                self.status.emit('Running DNS enumeration...')
                output = "[+] DNS Enumeration\n" + "-" * 80 + "\n"
                dns = DNSModule(self.target, verbose=self.verbose)
                result = dns.enumerate()
                output += result + "\n\n"
                self.output.emit(output)

                if report:
                    report.add_module_data('DNS', result)

                self.results['dns'] = result
                current_progress += progress_step
                self.progress.emit(min(current_progress, 100))

            # Subdomains
            if self.modules.get('subdomains'):
                self.status.emit('Enumerating subdomains...')
                output = "[+] Subdomain Enumeration\n" + "-" * 80 + "\n"
                subdomains = SubdomainModule(self.target, verbose=self.verbose)
                result = subdomains.enumerate()
                output += result + "\n\n"
                self.output.emit(output)

                if report:
                    report.add_module_data('Subdomains', result)

                self.results['subdomains'] = result
                current_progress += progress_step
                self.progress.emit(min(current_progress, 100))

            # Ports
            if self.modules.get('ports'):
                self.status.emit('Scanning ports...')
                output = "[+] Port Scanning\n" + "-" * 80 + "\n"
                scanner = PortScanner(self.target, verbose=self.verbose, timeout=2.0)
                result = scanner.scan_top_ports(50)
                output += result + "\n\n"
                self.output.emit(output)

                if report:
                    report.add_module_data('Port Scan', result)

                self.results['ports'] = result
                current_progress += progress_step
                self.progress.emit(min(current_progress, 100))

            # Complete
            output = "=" * 80 + "\n"
            output += f"[✓] Reconnaissance complete at {datetime.now().isoformat()}\n"

            if report:
                html_path = report.generate_html()
                txt_path = report.generate_txt()
                output += f"\n[+] HTML Report: {html_path}\n"
                output += f"[+] TXT Report: {txt_path}\n"
                self.results['report_html'] = str(html_path)
                self.results['report_txt'] = str(txt_path)

            self.output.emit(output)
            self.progress.emit(100)
            self.status.emit('✓ Scan complete')
            self.finished.emit(self.results)

        except Exception as e:
            self.error.emit(f"Scan failed: {str(e)}")
            self.status.emit('✗ Error')


class ReconToolWindow(QMainWindow):
    """Main window for the reconnaissance tool."""

    def __init__(self):
        """Initialize the main application window."""
        super().__init__()
        self.scan_worker = None
        self.last_results = {}

        self.setWindowTitle('Reconnaissance Tool - Professional Edition')
        self.setGeometry(100, 100, 1000, 900)
        self.setStyleSheet(self._get_stylesheet())

        self._create_ui()
        self._connect_signals()

    def _create_ui(self):
        """Create the user interface."""
        # Central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(15, 15, 15, 15)

        # Header
        header_layout = QHBoxLayout()
        title_label = QLabel('🔍 Professional Reconnaissance Tool')
        title_font = QFont('Arial', 16, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setStyleSheet('color: #2ecc71;')
        header_layout.addWidget(title_label)
        header_layout.addStretch()

        subtitle_label = QLabel('Automated intelligence gathering for security professionals')
        subtitle_font = QFont('Arial', 9)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setStyleSheet('color: #7f8c8d;')
        header_layout.addWidget(subtitle_label)

        main_layout.addLayout(header_layout)

        # Target input
        target_layout = QHBoxLayout()
        target_label = QLabel('Target Domain:')
        target_font = QFont('Arial', 10, QFont.Weight.Bold)
        target_label.setFont(target_font)
        target_layout.addWidget(target_label)

        self.target_input = QLineEdit()
        self.target_input.setPlaceholderText('example.com')
        self.target_input.setMinimumHeight(35)
        target_layout.addWidget(self.target_input)

        main_layout.addLayout(target_layout)

        # Module selection group
        modules_group = QGroupBox('Reconnaissance Modules')
        modules_layout = QGridLayout()

        self.checkbox_whois = QCheckBox('WHOIS Lookup')
        self.checkbox_whois.setChecked(True)
        self.checkbox_dns = QCheckBox('DNS Enumeration')
        self.checkbox_dns.setChecked(True)
        self.checkbox_subs = QCheckBox('Subdomain Enumeration')
        self.checkbox_subs.setChecked(True)
        self.checkbox_ports = QCheckBox('Port Scanning')
        self.checkbox_ports.setChecked(False)

        modules_layout.addWidget(self.checkbox_whois, 0, 0)
        modules_layout.addWidget(self.checkbox_dns, 0, 1)
        modules_layout.addWidget(self.checkbox_subs, 1, 0)
        modules_layout.addWidget(self.checkbox_ports, 1, 1)

        modules_group.setLayout(modules_layout)
        main_layout.addWidget(modules_group)

        # Options group
        options_group = QGroupBox('Options')
        options_layout = QHBoxLayout()

        self.checkbox_verbose = QCheckBox('Verbose Output')
        self.checkbox_report = QCheckBox('Generate Report')
        self.checkbox_report.setChecked(True)

        options_layout.addWidget(self.checkbox_verbose)
        options_layout.addWidget(self.checkbox_report)
        options_layout.addStretch()

        options_group.setLayout(options_layout)
        main_layout.addWidget(options_group)

        # Control buttons
        buttons_layout = QHBoxLayout()

        self.btn_scan = QPushButton('▶ START SCAN')
        self.btn_scan.setMinimumHeight(40)
        self.btn_scan.setStyleSheet(
            'background-color: #27ae60; color: white; font-weight: bold; font-size: 11pt;'
        )

        self.btn_clear = QPushButton('🧹 Clear Output')
        self.btn_clear.setMinimumHeight(40)
        self.btn_clear.setStyleSheet(
            'background-color: #e74c3c; color: white; font-weight: bold; font-size: 11pt;'
        )

        self.btn_export = QPushButton('💾 Export Report')
        self.btn_export.setMinimumHeight(40)
        self.btn_export.setStyleSheet(
            'background-color: #3498db; color: white; font-weight: bold; font-size: 11pt;'
        )

        btn_exit = QPushButton('❌ Exit')
        btn_exit.setMinimumHeight(40)
        btn_exit.setStyleSheet(
            'background-color: #7f8c8d; color: white; font-weight: bold; font-size: 11pt;'
        )

        buttons_layout.addWidget(self.btn_scan)
        buttons_layout.addWidget(self.btn_clear)
        buttons_layout.addWidget(self.btn_export)
        buttons_layout.addWidget(btn_exit)

        main_layout.addLayout(buttons_layout)

        # Output area label
        output_label = QLabel('Output Console:')
        output_font = QFont('Arial', 10, QFont.Weight.Bold)
        output_label.setFont(output_font)
        output_label.setStyleSheet('color: #3498db;')
        main_layout.addWidget(output_label)

        # Output text area
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setFont(QFont('Courier', 9))
        self.output_text.setStyleSheet(
            'background-color: #1a1a1a; color: #2ecc71; border: 1px solid #34495e;'
        )
        self.output_text.setMinimumHeight(200)
        main_layout.addWidget(self.output_text)

        # Progress bar
        progress_label = QLabel('Progress:')
        progress_font = QFont('Arial', 9)
        progress_label.setFont(progress_font)
        main_layout.addWidget(progress_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet(
            """
            QProgressBar {
                border: 1px solid #34495e;
                border-radius: 5px;
                text-align: center;
                background-color: #2c3e50;
            }
            QProgressBar::chunk {
                background-color: #27ae60;
            }
            """
        )
        self.progress_bar.setMinimumHeight(25)
        main_layout.addWidget(self.progress_bar)

        # Status bar
        self.statusBar().showMessage('Ready')

        # Connect button signals
        self.btn_scan.clicked.connect(self._start_scan)
        self.btn_clear.clicked.connect(self._clear_output)
        self.btn_export.clicked.connect(self._export_report)
        btn_exit.clicked.connect(self.close)

    def _connect_signals(self):
        """Connect custom signals."""
        pass

    def _start_scan(self):
        """Start reconnaissance scan."""
        target = self.target_input.text().strip()

        if not target:
            QMessageBox.warning(self, 'Error', 'Please enter a target domain')
            return

        # Disable button while scanning
        self.btn_scan.setEnabled(False)
        self.progress_bar.setValue(0)
        self.output_text.clear()
        self.statusBar().showMessage('Scanning...')

        # Create worker thread
        modules = {
            'whois': self.checkbox_whois.isChecked(),
            'dns': self.checkbox_dns.isChecked(),
            'subdomains': self.checkbox_subs.isChecked(),
            'ports': self.checkbox_ports.isChecked(),
        }

        self.scan_worker = ScanWorker(
            target,
            modules,
            self.checkbox_verbose.isChecked(),
            self.checkbox_report.isChecked(),
        )

        # Connect worker signals
        self.scan_worker.progress.connect(self._update_progress)
        self.scan_worker.status.connect(self._update_status)
        self.scan_worker.output.connect(self._append_output)
        self.scan_worker.finished.connect(self._scan_finished)
        self.scan_worker.error.connect(self._scan_error)

        # Start worker
        self.scan_worker.start()

    def _clear_output(self):
        """Clear output area."""
        self.output_text.clear()
        self.progress_bar.setValue(0)
        self.statusBar().showMessage('Ready')

    def _export_report(self):
        """Export scan results."""
        if not self.last_results:
            QMessageBox.warning(self, 'No Results', 'No scan results to export')
            return

        html_path = self.last_results.get('report_html')
        if html_path:
            QMessageBox.information(
                self,
                'Report Generated',
                f'Report successfully generated!\n\nLocation: {html_path}'
            )

    def _update_progress(self, value: int):
        """Update progress bar."""
        self.progress_bar.setValue(value)

    def _update_status(self, status: str):
        """Update status bar."""
        self.statusBar().showMessage(status)

    def _append_output(self, text: str):
        """Append text to output area."""
        self.output_text.moveCursor(QTextCursor.MoveOperation.End)
        self.output_text.insertPlainText(text)

    def _scan_finished(self, results: dict):
        """Handle scan completion."""
        self.last_results = results
        self.btn_scan.setEnabled(True)
        self.statusBar().showMessage('✓ Scan complete')

    def _scan_error(self, error: str):
        """Handle scan error."""
        self.output_text.moveCursor(QTextCursor.MoveOperation.End)
        self.output_text.insertPlainText(f"\n[!] {error}\n")
        self.btn_scan.setEnabled(True)
        self.statusBar().showMessage('✗ Error')

    @staticmethod
    def _get_stylesheet() -> str:
        """
        Get application stylesheet.

        Returns:
            CSS stylesheet string
        """
        return """
        QMainWindow {
            background-color: #2c3e50;
        }
        QWidget {
            background-color: #2c3e50;
            color: #ecf0f1;
        }
        QLabel {
            color: #ecf0f1;
        }
        QLineEdit, QTextEdit, QComboBox {
            background-color: #34495e;
            color: #ecf0f1;
            border: 1px solid #555555;
            border-radius: 3px;
            padding: 5px;
        }
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
            border: 2px solid #3498db;
        }
        QPushButton {
            border-radius: 3px;
            font-weight: bold;
        }
        QPushButton:hover {
            opacity: 0.9;
        }
        QPushButton:pressed {
            opacity: 0.8;
        }
        QGroupBox {
            color: #ecf0f1;
            border: 1px solid #555555;
            border-radius: 3px;
            padding-top: 10px;
            margin-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 3px 0 3px;
        }
        QCheckBox {
            color: #ecf0f1;
            spacing: 5px;
        }
        QStatusBar {
            background-color: #1a1a1a;
            color: #2ecc71;
        }
        """


def main():
    """Main entry point for PyQt6 application."""
    app = QApplication(sys.argv)
    window = ReconToolWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()