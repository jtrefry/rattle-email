<p align="center">
  <img src="docs/brand/banner.jpg" width="100%" alt="rattle-email: Write an email as HTML. Every value in it is escaped. The picture is of Petalfall, a pink rattlesnake under cherry blossoms.">
</p>

<h1 align="center">rattle-email</h1>

<p align="center">
  <b>Email for <a href="https://github.com/anthropics/rattle">Rattle</a>: build a message, and hand it to a mail program on the same machine.</b>
</p>

<p align="center">
  <a href="https://github.com/jtrefry/rattle-email/actions/workflows/test.yml"><img src="https://github.com/jtrefry/rattle-email/actions/workflows/test.yml/badge.svg?branch=main" alt="Tests"></a>
  <img src="https://img.shields.io/badge/never_panics-proved-12a071" alt="Never panics: proved">
  <img src="https://img.shields.io/badge/status-research_preview-orange" alt="Status: research preview">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="#an-example">An example</a> · <a href="#what-is-in-it">What is in it</a> · <a href="#send-it">Send it</a> · <a href="#use-it-in-your-app">Use it</a> · <a href="https://github.com/jtrefry/rattle-framework">The whole family</a>
</p>

The body is built with [rattle-html](https://github.com/jtrefry/rattle-html), so a customer's name cannot become markup in the message. An address or a subject with a line break in it is refused, so nobody can add a recipient of their own.

**Building an app?** Start one level up, where more is done for you: [rattle-web](https://github.com/jtrefry/rattle-web) for websites and web apps, or [rattle-tiny-api](https://github.com/jtrefry/rattle-tiny-api) for JSON APIs. They are frameworks for building with AI, where the compiler checks the work, and this library is one of the parts that you can add.

## An example

```rust
#![dialect(Rust)]
#![never_panics]

use std::io;
use std::process::ExitCode;

use email::{Address, Mail, Message, Relay};
use html::Html;

/// What Ana gets. Her name is from a form, and may be anything.
fn receipt(name: &str, email: &str, total: &str) -> io::Result<Message> {
    let shop = Address::new("shop@example.com")?.named("The Snake Shop")?;
    let customer = Address::new(email)?.named(name)?;
    let mut page = Html::new();
    page.element_text("h1", &[("style", "color:#12a071")], &format!("Thank you, {name}!"));
    page.element_text("p", &[], &format!("You paid {total}."));
    let text = format!("Thank you, {name}!\n\nYou paid {total}.\n");
    Ok(Message::new(shop, customer, "Your receipt", &text)?.html(page))
}

fn run() -> Result<(), String> {
    let message = receipt("Ana <3", "ana@localhost", "12 \u{20ac}").map_err(|error| error.to_string())?;
    let port = std::env::var("MAIL_PORT").ok().and_then(|port| port.parse().ok()).unwrap_or(25);
    Mail::new(Relay::here(port)).send(&message).map_err(|error| error.to_string())
}

fn main() -> ExitCode {
    match run() {
        Ok(()) => {
            base::print("the mail program has it\n");
            ExitCode::SUCCESS
        }
        Err(error) => {
            base::log(&error);
            ExitCode::FAILURE
        }
    }
}
```

CI builds this program on every change, the compiler proves that it cannot panic, and Python's own email parser reads what it sends.

## What is in it

| Part | What for |
|---|---|
| `Address::new(email)`, `.named(name)` | Somebody's address, checked. A line break or a second address in it is refused, with an error that you can show to whoever typed it |
| `Message::new(from, to, subject, text)` | A message in plain text. The subject is one line, or it is refused |
| `.html(html)` | The same words with markup, as [`Html`](https://github.com/jtrefry/rattle-html), which escapes the values that you put in |
| `.also_to`, `.cc`, `.bcc`, `.reply_to` | More people. Nobody sees those in `bcc` |
| `Mail::new(Relay::here(port))` | Sends through a mail program on this machine |
| `Mail::memory()`, `mail.sent()` | For your tests: nothing is sent, and you can read every message |
| `NotSent::Later`, `NotSent::Never` | Whether another try can help, and what the mail program said. That may name the address, so mind who reads your log |
| `Sender` | The trait to implement for a new way to send |

## Send it

Rattle has no TLS, and so it cannot reach a provider such as Postmark or Amazon SES by itself. A mail program beside your app can. It takes the message, encrypts it, and tries again when the other side is away:

| Where | Mail program | Port |
|---|---|---|
| On your own computer | [Mailpit](https://github.com/axllent/mailpit), which shows every message on a page and delivers none | 1025 |
| On a server | [Postfix](https://www.postfix.org/), set up to pass messages on to your provider | 25 |

Messages straight from a new server often end up as spam, so let a provider deliver them.

`Relay::unencrypted(address)` reaches a mail program on another machine. Everybody on the way can read the messages, so it is only for a private network.

**In a request, do not wait for the mail program.** Add a job with [rattle-jobs](https://github.com/jtrefry/rattle-jobs) in the same change as the record that it is about, and send from the worker. It tries again after `NotSent::Later`. An email can then arrive twice, if the connection broke at the very end. After `NotSent::Never`, let the job fail.

Files as attachments are not here yet.

## Use it in your app

In an app that [rattle-framework](https://github.com/jtrefry/rattle-framework/blob/main/docs/start.md) started, this is all:

```sh
python3 libs/rattle-framework/scripts/app.py add email
```

In any other, add this to `MODULE.bazel`, and `@rattle_email//:email` to the `deps` in `BUILD.bazel`:

```
bazel_dep(name = "rattle_email")
local_path_override(
    module_name = "rattle_email",
    path = "../rattle-email",
)
```

Rattle has no package registry, so an app names the folder of each library it uses. It needs `rattle-base` and `rattle-html` the same way.

## See the family in a live game

[![A hiker on a forest path at a coiled golden rattlesnake, with a red ring that shows how far it can bite.](https://raw.githubusercontent.com/jtrefry/rattle-trail/main/docs/images/trail.jpg)](https://rattletrail.com)

**[Play Rattle Trail now](https://rattletrail.com)**, free in your browser. It is a multiplayer 3D game, and the showcase for the whole family. The game does not use this library. The [game's code](https://github.com/jtrefry/rattle-trail) is open too.

## Read this before you ship

- **Rattle is a research preview.** Anthropic says it is not security audited and should not be used in production. The same goes for this library.
- **What is proved:** memory safety, and that no function here can panic, whatever it is given. The rest is tested, not proved. Rattle's [threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md) says what its proofs rest on.
- **Running out of memory** still ends the process.
- **An address that looks right may still be wrong,** or belong to somebody else. Send a link to it, and believe it when somebody opens that.
- **Anybody could use your form to write to strangers.** Limit how often it may be sent, for example with [rattle-rate-limit](https://github.com/jtrefry/rattle-rate-limit).

## The family

This library is one of many small ones, each with one job, so that an app carries only what it uses. It is built on [rattle-html](https://github.com/jtrefry/rattle-html) and [rattle-base](https://github.com/jtrefry/rattle-base). [rattle-framework](https://github.com/jtrefry/rattle-framework) has [the goals](https://github.com/jtrefry/rattle-framework/blob/main/docs/goals.md), and [how the libraries fit together](https://github.com/jtrefry/rattle-framework/blob/main/docs/dependencies.md).

To work on this library, start with [AGENTS.md](AGENTS.md), and test with `bazel test //...` on x86-64 Linux.

The snake at the top is Petalfall. It was drawn with the tools of [Rattle Trail](https://github.com/jtrefry/rattle-trail), and is not in the game yet.

MIT License. See [LICENSE](LICENSE). An independent project, not affiliated with Anthropic.
