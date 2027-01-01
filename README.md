<p align="center">
  <img src="docs/brand/banner.jpg" width="100%" alt="rattle-framework-email: Send email from your app, with every value checked. The picture is of Petalfall, a pink rattlesnake under cherry blossoms.">
</p>

<h1 align="center">rattle-framework-email</h1>

<p align="center">
  <b>Sends email from your <a href="https://github.com/anthropics/rattle">Rattle</a> app, through a mail program such as Postfix.</b>
</p>

<p align="center">
  <a href="https://github.com/jtrefry/rattle-framework-email/actions/workflows/test.yml"><img src="https://github.com/jtrefry/rattle-framework-email/actions/workflows/test.yml/badge.svg?branch=main" alt="Tests"></a>
  <img src="https://img.shields.io/badge/never_panics-proved-12a071" alt="Never panics: proved">
  <img src="https://img.shields.io/badge/status-research_preview-orange" alt="Status: research preview">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="#the-design">The design</a> · <a href="#an-example">Example</a> · <a href="#what-is-included">What is included</a> · <a href="#how-do-i-add-this-library-to-my-app">How do I add this library to my app?</a> · <a href="https://github.com/jtrefry/rattle-framework">All libraries</a>
</p>

## The design

You create a message with a sender, a recipient, a subject and a body. The library checks each part, and then hands the message to a mail program, such as Postfix, that runs on the same server. The mail program delivers it.

**Building an app?** Start with a framework: [rattle-framework-web](https://github.com/jtrefry/rattle-framework-web) for websites, or [rattle-framework-api](https://github.com/jtrefry/rattle-framework-api) for JSON APIs. You can add this library to either one.

## Why it is built this way

**Why it checks every part.** An email is plain text with one header on each line. If a visitor can put a line break into a subject or a name, they can add headers of their own, and use your app to send spam. This library refuses line breaks in those places.

**Why it needs a mail program.** Online services such as Postmark and Amazon SES require an encrypted connection (TLS), which Rattle does not support yet. A mail program can make that connection for your app. It also tries again if the other side is not available.

## An example

This program sends a receipt.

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

CI builds this program on every change, and the compiler proves that it cannot panic. CI also reads the message with Python's own email parser to check that it is correct.

## What is included

| Name | What it does |
|---|---|
| `Address::new(email)`, `.named(name)` | Checks an email address. If it is not valid, the error is one you can show to the person who typed it |
| `Message::new(from, to, subject, text)` | Creates a message in plain text |
| `.html(html)` | Adds an HTML version, built with [rattle-framework-html](https://github.com/jtrefry/rattle-framework-html), which escapes the values you put in it |
| `.also_to`, `.cc`, `.bcc`, `.reply_to` | Adds more recipients, or another address for replies. Nobody can see who is in `bcc` |
| `Mail::new(Relay::here(port))` | Sends messages through the mail program on this server |
| `Mail::memory()`, `mail.sent()` | For your tests: keeps the messages in memory instead of sending them, so that you can check them |
| `NotSent::Later`, `NotSent::Never` | The error when a message was not sent. `Later` means that it is worth trying again |
| `Sender` | The trait to implement if you want to send messages in another way |

Attachments are not supported yet.

## Set up a mail program

| Where | Mail program | Port |
|---|---|---|
| On your own computer | [Mailpit](https://github.com/axllent/mailpit). It shows the messages on a web page and never delivers them | 1025 |
| On a server | [Postfix](https://www.postfix.org/), set up to send through an email service | 25 |

Use an email service rather than sending directly from your server. Messages from an unknown server often end up in the spam folder.

If the mail program runs on a different machine, use `Relay::unencrypted(address)`. The messages are then sent without encryption, so only do this on a private network.

## Use it in a web app

Keep one `Mail` in your app, and send each kind of message from its own function. If an address is not valid, the visitor gets the status `400`. If the message cannot be sent, the visitor gets `500`, and the reason is written to the log.

```rust
struct App {
    mail: Arc<Mail<Relay>>,
}

fn welcome(mail: &Mail<Relay>, name: &str, email: &str) -> io::Result<()> {
    let shop = Address::new("shop@example.com")?;
    let subject = format!("Willkommen im Terrarium, {name}! Schön, dass du da bist. 🐍 Viel Spaß mit den Schlangen");
    let text = "Your account is ready.\n";
    mail.send(&Message::new(shop, Address::new(email)?, &subject, text)?)?;
    Ok(())
}
```

In a handler that returns `Result<_, HttpError>`, write `welcome(&app.mail, &name, &email)?`. In your tests, create the app with `Mail::memory()`, and look at `mail.sent()` afterwards.

## Send emails in the background

Sending can take a while, so do not make a visitor wait for it. Add a job with [rattle-framework-jobs](https://github.com/jtrefry/rattle-framework-jobs) and let a worker send the message. If sending returns `NotSent::Later`, try the job again later. If it returns `NotSent::Never`, give up on it.

In rare cases an email is sent twice. This can happen when the connection breaks right after the mail program accepted the message.

The error text can include the recipient's address, because it often comes from the mail program. Keep that in mind if you write it to a log.

## How do I add this library to my app?

How you add this library depends on how you created the app. An app that you created with [rattle-framework](https://github.com/jtrefry/rattle-framework/blob/main/docs/start.md) already has the script and the library folders. An app that you set up by hand needs a clone of this library, or the shared registry instructions on that start page.

### How do I add it with the script?

If you created your app with rattle-framework, run the add command in the app's folder. The script adds this library, and it also adds any other libraries that this one needs.

```sh
python3 libs/rattle-framework/scripts/app.py add email
```

### How do I add it by hand?

If you set up your app by hand, clone this library next to the app. The module name is `rattle_framework_email`. Add this to `MODULE.bazel`, and add `@rattle_framework_email//:email` to the `deps` in `BUILD.bazel`:

```
bazel_dep(name = "rattle_framework_email")
local_path_override(
    module_name = "rattle_framework_email",
    path = "../rattle-framework-email",
)
```

This library also needs `rattle-framework-base` and `rattle-framework-html`. Add those two libraries in the same way.

The shared instructions for cloning a library, and for using the community registry, are on [docs/start.md](https://github.com/jtrefry/rattle-framework/blob/main/docs/start.md).

## See it in a real game

[![A hiker on a forest path at a coiled golden rattlesnake, with a red ring that shows how far it can bite.](https://raw.githubusercontent.com/jtrefry/rattle-trail/main/docs/images/trail.jpg)](https://rattletrail.com)

**[Play Rattle Trail now](https://rattletrail.com)**, free in your browser. It is a multiplayer 3D game, and the showcase for the whole family. The game does not use this library. The [game's code](https://github.com/jtrefry/rattle-trail) is open too.

## Before you use it in production

- **Rattle is a research preview.** Anthropic says that it has not been security audited and should not be used in production. The same is true of this library.
- **Know what the proof covers.** The compiler proves that this library is memory safe and can never panic. It also proves that `Address::new` keeps your address exactly as you wrote it, and refuses one with more than 254 bytes. A name and a subject are also kept exactly as you wrote them, and refused if they have a line break or another control character of ASCII in them, so neither can add a header to the message. And each function that adds something to a message, such as `Message::bcc`, is proved to change nothing else in it. For everything else, we use tests to check that the library does the right thing. [Rattle's threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md) explains what the proofs assume.
- **Running out of memory** still stops the program.
- **A valid address may not belong to the person who typed it.** Send a confirmation link, and wait until someone opens it.
- **A contact form can be abused to send email to strangers.** Limit how often it can be used, for example with [rattle-framework-rate-limit](https://github.com/jtrefry/rattle-framework-rate-limit).

## More

This is one of the small libraries that make up [rattle-framework](https://github.com/jtrefry/rattle-framework). Its documentation explains [the goals](https://github.com/jtrefry/rattle-framework/blob/main/docs/goals.md), [how the libraries fit together](https://github.com/jtrefry/rattle-framework/blob/main/docs/dependencies.md), and [every feature you can use today](https://github.com/jtrefry/rattle-framework/blob/main/docs/features.md).

To work on this library, start with [AGENTS.md](AGENTS.md). Run the tests with `bazel test //...` on x86-64 Linux.

The snake at the top is Petalfall. It was drawn with the tools of [Rattle Trail](https://github.com/jtrefry/rattle-trail), and is not in the game yet.

MIT License. See [LICENSE](LICENSE). An independent project, not affiliated with Anthropic.
