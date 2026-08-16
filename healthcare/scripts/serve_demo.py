#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Serve the JK Healthcare ERP click-through demo."""

from __future__ import print_function

import os
import sys

try:
	from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
except ImportError:  # pragma: no cover
	from SimpleHTTPServer import SimpleHTTPRequestHandler
	from SocketServer import ThreadingTCPServer as ThreadingHTTPServer


def main():
	root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "public", "erp_demo"))
	port = int(os.environ.get("ERP_DEMO_PORT", "8765"))
	os.chdir(root)
	server = ThreadingHTTPServer(("0.0.0.0", port), SimpleHTTPRequestHandler)
	print("JK Healthcare ERP demo: http://127.0.0.1:%s/" % port)
	print("Serving %s" % root)
	server.serve_forever()


if __name__ == "__main__":
	try:
		main()
	except KeyboardInterrupt:
		sys.exit(0)
