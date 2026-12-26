#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Take the example's message as a mail program would, and read it with Python's own parser.

    check_mime.py PROGRAM
"""

import email
import email.policy
import os
import re
import socket
import subprocess
import sys
import threading
from email.utils import parsedate_to_datetime


def serve(listener, heard):
    stream, _ = listener.accept()
    with stream, stream.makefile("rwb") as file:
        def say(text):
            file.write(text.encode() + b"\r\n")
            file.flush()

        say("220 ready")
        for line in file:
            word = line.split()[0].upper()
            heard["talk"] = heard.get("talk", b"") + line
            if word == b"DATA":
                say("354 go")
                body = b""
                while not body.endswith(b"\r\n.\r\n"):
                    body += file.readline()
                heard["message"] = body[:-3]
            say("250 ok")
            if word == b"QUIT":
                return


def main():
    listener = socket.create_server(("127.0.0.1", 0))
    listener.settimeout(20)
    heard = {}
    server = threading.Thread(target=serve, args=(listener, heard), daemon=True)
    server.start()
    port = str(listener.getsockname()[1])
    done = subprocess.run([sys.argv[1]], env={**os.environ, "MAIL_PORT": port}, capture_output=True, text=True, timeout=20)
    server.join(5)
    assert done.returncode == 0, done.stderr
    message = email.message_from_bytes(heard["message"], policy=email.policy.default)
    assert not message.defects, message.defects
    assert message["subject"] == "Your receipt"
    sender, to = message["from"].addresses[0], message["to"].addresses[0]
    assert (sender.display_name, sender.addr_spec) == ("The Snake Shop", "shop@example.com"), sender
    assert (to.display_name, to.addr_spec) == ("Ana <3", "ana@localhost"), to
    assert re.fullmatch(r"<[0-9a-f]{32}@example\.com>", message["message-id"])
    assert parsedate_to_datetime(message["date"]).year >= 2026
    plain = message.get_body(("plain",)).get_content()
    assert plain.replace("\r\n", "\n") == "Thank you, Ana <3!\n\nYou paid 12 \u20ac.\n", plain
    markup = message.get_body(("html",)).get_content()
    assert "Thank you, Ana &lt;3!</h1><p>You paid 12 \u20ac.</p>" in markup, markup
    print("Python reads the message as it was written")


if __name__ == "__main__":
    main()
