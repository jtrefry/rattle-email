# Agent notes

- **Before you change anything, read the [framework goals](https://github.com/jtrefry/rattle-framework/blob/main/docs/goals.md) and [how the libraries fit together](https://github.com/jtrefry/rattle-framework/blob/main/docs/dependencies.md).** If a change works against them, stop and raise it.
- Follow the [rules for every library](https://github.com/jtrefry/rattle-framework/blob/main/AGENTS.md).
- Its one job: build an email message, and hand it to a mail program on the same machine. Anything else belongs in another library.
- It may be built on `rattle-framework-html`, `rattle-framework-base`, and nothing else. A provider such as Postmark becomes a library of its own that implements `Sender`, once there is TLS.
- Whatever comes from outside is checked in `Address` and `Message::new`, and nowhere later. `to_mime` writes only what cannot start a new line or a new header: plain ASCII, or base64.
- Never put an address or a message into an error or a log ourselves. A mail program's own answer may name an address, and `NotSent` says so.
- **Check an answer against every code that the standard allows for that command.** `RCPT TO` has two that mean yes: 250, and 251 for mail that is passed on. Each has a test.
- An address, a subject and a name are kept exactly as written, or refused. Their contracts say so, and that no subject or name has a control character of ASCII in it. The rule is in `specs/Lib.antt`.
- `scripts/check_mime.py bazel-bin/receipt bazel-bin/welcome` reads the examples' messages with Python's parser. Run it when you change `src/message.rt` or `src/relay.rt`.
- A change is done when `bazel test //...` passes on Linux.
