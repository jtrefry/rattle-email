#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Take the examples' messages as a mail program would, and read them with Python's own parser.

    check_mime.py bazel-bin/receipt bazel-bin/welcome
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


def sent_by(program):
    """The message that a program sends."""
    listener = socket.create_server(("127.0.0.1", 0))
    listener.settimeout(20)
    heard = {}
    server = threading.Thread(target=serve, args=(listener, heard), daemon=True)
    server.start()
    port = str(listener.getsockname()[1])
    done = subprocess.run([program], env={**os.environ, "MAIL_PORT": port}, capture_output=True, text=True, timeout=20)
    server.join(5)
    assert done.returncode == 0, done.stderr
    # RFC 5322 and RFC 2047 set these limits.
    head = heard["message"].split(b"\r\n\r\n")[0].decode("ascii")
    assert all(len(line) <= 998 for line in head.split("\r\n")), head
    assert all(len(word) <= 75 for word in re.findall(r"=\?[^ ]*\?=", head)), head
    message = email.message_from_bytes(heard["message"], policy=email.policy.default)
    assert not message.defects, message.defects
    for name, value in message.items():
        assert not value.defects, (name, value.defects)
    return message


def check_receipt(message):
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


def check_welcome(message):
    assert message["subject"] == "Willkommen im Terrarium, Ana! Sch\u00f6n, dass du da bist. \U0001f40d Viel Spa\u00df mit den Schlangen", message["subject"]
    assert message.get_content_type() == "text/plain"
    assert message.get_content().replace("\r\n", "\n") == "Your account is ready.\n"


def main():
    receipt, welcome = sys.argv[1:]
    check_receipt(sent_by(receipt))
    check_welcome(sent_by(welcome))
    print("Python reads the messages as they were written")


if __name__ == "__main__":
    main()
