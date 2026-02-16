"""
PySimpleGUI Interface - Easy-to-use graphical interface for recon tool.

Provides a clean, simple GUI using PySimpleGUI for intuitive recon operations.
"""

import gui_simple as sg
import threading
from datetime import datetime
import logging

from modules import (
    WhoisModule,
    DNSModule,
    SubdomainModule,
    PortScanner,
    ReportGenerator,
)

logger = logging.getLogger(__name__)


class ReconGUI:
    """PySimpleGUI-based reconnaissance tool interface."""

    def __init__(self):
        """Initialize GUI with theme and settings."""
        sg.theme('DarkBlue3')
        sg.set_options(font=('Arial', 10))

    def create_layout(self):
        """
        Create the GUI layout.

        Returns:
            List representing the window layout
        """
        layout = [
            # Header
            [sg.Text(
                '🔍 Professional Reconnaissance Tool',
                font=('Arial', 16, 'bold'),
                text_color='#2ecc71'
            )],
            [sg.Text('Quick scan for penetration testing engagements', 
                    font=('Arial', 9), text_color='gray')],

            [sg.Separator()],

            # Target input
            [sg.Text('Target Domain:', size=(15, 1), font=('Arial', 10, 'bold')),
             sg.Input(
                 key='-TARGET-',
                 size=(40, 1),
                 placeholder_text='example.com',
                 font=('Arial', 10)
             )],

            [sg.Separator()],

            # Module selection
            [sg.Text('Select Modules:', font=('Arial', 11, 'bold'), text_color='#3498db')],
            [sg.Checkbox('✓ WHOIS Lookup', key='-WHOIS-', default=True, size=(20, 1)),
             sg.Checkbox('✓ DNS Enumeration', key='-DNS-', default=True, size=(20, 1))],
            [sg.Checkbox('✓ Subdomain Enumeration', key='-SUBDOMAINS-', default=True, size=(20, 1)),
             sg.Checkbox('✓ Port Scanning', key='-PORTS-', default=False, size=(20, 1))],

            [sg.Separator()],

            # Options
            [sg.Checkbox('Verbose Output', key='-VERBOSE-', size=(20, 1)),
             sg.Checkbox('Generate Report', key='-REPORT-', default=True, size=(20, 1))],

            [sg.Separator()],

            # Control buttons
            [
                sg.Button(
                    '▶ START SCAN',
                    button_color=('white', '#27ae60'),
                    size=(15, 2),
                    font=('Arial', 11, 'bold'),
                    key='-START-'
                ),
                sg.Button(
                    '🧹 Clear Output',
                    button_color=('white', '#e74c3c'),
                    size=(15, 2),
                    font=('Arial', 11, 'bold')
                ),
                sg.Button(
                    '💾 Export Report',
                    button_color=('white', '#3498db'),
                    size=(15, 2),
                    font=('Arial', 11, 'bold')
                ),
                sg.Button(
                    '❌ Exit',
                    button_color=('white', '#7f8c8d'),
                    size=(10, 2),
                    font=('Arial', 11, 'bold')
                ),
            ],

            [sg.Separator()],

            # Output area
            [sg.Text('Output Console:', font=('Arial', 10, 'bold'), text_color='#3498db')],
            [sg.Multiline(
                size=(85, 20),
                key='-OUTPUT-',
                disabled=True,
                font=('Courier', 9),
                background_color='#1a1a1a',
                text_color='#2ecc71',
                border_width=1,
            )],

            # Progress bar
            [sg.ProgressBar(
                100,
                orientation='h',
                size=(85, 20),
                key='-PROGRESS-',
                bar_color=('#27ae60', '#2c3e50'),
            )],

            # Status bar
            [sg.Text(
                'Ready',
                key='-STATUS-',
                text_color='#2ecc71',
                font=('Arial', 9),
                relief=sg.RELIEF_SUNKEN,
                size=(83, 1)
            )],
        ]

        return layout

    def run(self):
        """
        Main event loop for GUI.

        Handles user interactions and coordinates module execution.
        """
        window = sg.Window(
            'Reconnaissance Tool',
            self.create_layout(),
            finalize=True,
            size=(900, 1000),
            resizable=True,
            element_justification='center'
        )

        output_elem = window['-OUTPUT-']
        progress_elem = window['-PROGRESS-']
        status_elem = window['-STATUS-']

        # Store scan results for export
        self.last_scan_results = {}

        while True:
            event, values = window.read()

            # Exit events
            if event == sg.WINDOW_CLOSED or event == 'Exit':
                break

            # Start scan
            if event == '-START-':
                self._handle_scan(
                    values,
                    output_elem,
                    progress_elem,
                    status_elem,
                    window
                )

            # Clear output
            elif event == 'Clear Output':
                output_elem.update('')
                progress_elem.update_bar(0)
                status_elem.update('Ready', text_color='#2ecc71')

            # Export report
            elif event == 'Export Report':
                self._export_report(output_elem, window)

        window.close()

    def _handle_scan(self, values, output_elem, progress_elem, status_elem, window):
        """
        Handle scan execution in separate thread.

        Args:
            values: GUI values from event
            output_elem: Output text element
            progress_elem: Progress bar element
            status_elem: Status text element
            window: GUI window reference
        """
        target = values['-TARGET-'].strip()

        if not target:
            sg.popup_error('Please enter a target domain', title='Error')
            return

        # Run scan in thread to prevent GUI freezing
        scan_thread = threading.Thread(
            target=self._scan_thread,
            args=(
                target,
                values,
                output_elem,
                progress_elem,
                status_elem,
                window
            ),
            daemon=True
        )
        scan_thread.start()

    def _scan_thread(self, target, values, output_elem, progress_elem, status_elem, window):
        """
        Execute reconnaissance scan in background thread.

        Args:
            target: Target domain
            values: GUI values
            output_elem: Output element
            progress_elem: Progress bar element
            status_elem: Status element
            window: Window reference for updates
        """
        verbose = values['-VERBOSE-']
        output = f"[*] Starting reconnaissance on {target}\n"
        output += f"[*] Start time: {datetime.now().isoformat()}\n"
        output += "=" * 80 + "\n\n"

        report = ReportGenerator(target) if values['-REPORT-'] else None
        progress_step = 100 / 4  # 4 modules max
        current_progress = 0

        try:
            # WHOIS
            if values['-WHOIS-']:
                status_elem.update('Running WHOIS lookup...', text_color='#f39c12')
                window.refresh()

                output += "[+] WHOIS Lookup\n"
                output += "-" * 80 + "\n"
                whois = WhoisModule(target, verbose=verbose)
                whois_result = whois.lookup()
                output += whois_result + "\n\n"

                if report:
                    report.add_module_data('WHOIS', whois_result)

                current_progress += progress_step
                progress_elem.update_bar(int(current_progress))
                window.refresh()

            # DNS
            if values['-DNS-']:
                status_elem.update('Running DNS enumeration...', text_color='#f39c12')
                window.refresh()

                output += "[+] DNS Enumeration\n"
                output += "-" * 80 + "\n"
                dns = DNSModule(target, verbose=verbose)
                dns_result = dns.enumerate()
                output += dns_result + "\n\n"

                if report:
                    report.add_module_data('DNS', dns_result)

                current_progress += progress_step
                progress_elem.update_bar(int(current_progress))
                window.refresh()

            # Subdomains
            if values['-SUBDOMAINS-']:
                status_elem.update('Enumerating subdomains...', text_color='#f39c12')
                window.refresh()

                output += "[+] Subdomain Enumeration\n"
                output += "-" * 80 + "\n"
                subdomains = SubdomainModule(target, verbose=verbose)
                subdomain_result = subdomains.enumerate()
                output += subdomain_result + "\n\n"

                if report:
                    report.add_module_data('Subdomains', subdomain_result)

                current_progress += progress_step
                progress_elem.update_bar(int(current_progress))
                window.refresh()

            # Ports
            if values['-PORTS-']:
                status_elem.update('Scanning ports (top 50)...', text_color='#f39c12')
                window.refresh()

                output += "[+] Port Scanning\n"
                output += "-" * 80 + "\n"
                scanner = PortScanner(target, verbose=verbose, timeout=2.0)
                port_result = scanner.scan_top_ports(50)
                output += port_result + "\n\n"

                if report:
                    report.add_module_data('Port Scan', port_result)

                current_progress += progress_step
                progress_elem.update_bar(int(current_progress))
                window.refresh()

            # Complete
            output += "=" * 80 + "\n"
            output += f"[✓] Reconnaissance complete at {datetime.now().isoformat()}\n"

            if report:
                html_path = report.generate_html()
                txt_path = report.generate_txt()
                output += f"\n[+] HTML Report: {html_path}\n"
                output += f"[+] TXT Report: {txt_path}\n"
                self.last_scan_results = {
                    'target': target,
                    'html': html_path,
                    'txt': txt_path,
                }

            output_elem.update(output)
            progress_elem.update_bar(100)
            status_elem.update('✓ Scan complete', text_color='#2ecc71')

        except Exception as e:
            output += f"\n[!] Error: {str(e)}\n"
            output_elem.update(output)
            status_elem.update(f'Error: {str(e)}', text_color='#e74c3c')

    def _export_report(self, output_elem, window):
        """
        Export scan results.

        Args:
            output_elem: Output element
            window: Window reference
        """
        if not self.last_scan_results:
            sg.popup_warning('No scan results to export', title='Warning')
            return

        html_path = self.last_scan_results.get('html')
        if html_path:
            sg.popup(
                f'Report generated successfully!\n\n'
                f'Location: {html_path}',
                title='Report Generated'
            )


def main():
    """Main entry point for PySimpleGUI interface."""
    gui = ReconGUI()
    gui.run()


if __name__ == '__main__':
    main()