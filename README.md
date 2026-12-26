<p align="center">
  <img src="docs/brand/banner.jpg" width="100%" alt="rattle-email: Write an email as HTML. Every value in it is escaped. The picture is of Petalfall, a pink rattlesnake under cherry blossoms.">
</p>

<h1 align="center">rattle-email</h1>

<p align="center">
  <b>Email for <a href="https://github.com/anthropics/rattle">Rattle</a>: build a message, and hand it to a mail program on the same machine.</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-planned-lightgrey" alt="Status: planned">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="#what-it-will-do">What it will do</a> · <a href="#until-it-is-here">Until it is here</a> · <a href="https://github.com/jtrefry/rattle-framework">The whole family</a>
</p>

The body will be built with [rattle-html](https://github.com/jtrefry/rattle-html), so a customer's name cannot become markup in the message. An address or a subject with a line break in it will be refused, so nobody can add a recipient of their own.

**This library is planned. There is no code here to use yet.** [Until it is here](#until-it-is-here) says what to use today.

**Building an app?** Start one level up, where more is done for you: [rattle-web](https://github.com/jtrefry/rattle-web) for websites and web apps, or [rattle-tiny-api](https://github.com/jtrefry/rattle-tiny-api) for JSON APIs. They are frameworks for building with AI, where the compiler checks the work, and this library will be one of the parts that you can add.

## What it will do

| Part | What for |
|---|---|
| A message | Plain text and HTML, with a subject and recipients that are checked |
| Handing it over | To a mail program on the same machine, which sends it on |
| Tests | The message is a value, so a test can read it without sending anything |

Sending through a provider such as Postmark or Amazon SES needs `https://`, which Rattle cannot do yet. Each provider will be a small library of its own. [What waits for TLS](https://github.com/jtrefry/rattle-framework/blob/main/docs/plans/tls.md) has the plan.

## Until it is here

No library here does this yet.

[What you can use today](https://github.com/jtrefry/rattle-framework/blob/main/docs/features.md) lists every feature of the family and where it is.

## See the family in a live game

[![A hiker on a forest path at a coiled golden rattlesnake, with a red ring that shows how far it can bite.](https://raw.githubusercontent.com/jtrefry/rattle-trail/main/docs/images/trail.jpg)](https://rattletrail.com)

**[Play Rattle Trail now](https://rattletrail.com)**, free in your browser. It is a multiplayer 3D game, and the showcase for the whole family. The game does not use this library. The [game's code](https://github.com/jtrefry/rattle-trail) is open too.

## Read this first

- **Rattle is a research preview.** Anthropic says it is not security audited and should not be used in production. The same will go for this library.
- **Rattle builds on x86-64 Linux.**
- **There is no release date.** [The plan](https://github.com/jtrefry/rattle-framework/blob/main/docs/plan.md) has the order of work.

## The family

This library is one of many small ones, each with one job, so that an app carries only what it uses. It will be built on `rattle-html`, `rattle-base`. [rattle-framework](https://github.com/jtrefry/rattle-framework) has [the goals](https://github.com/jtrefry/rattle-framework/blob/main/docs/goals.md), and [how the libraries fit together](https://github.com/jtrefry/rattle-framework/blob/main/docs/dependencies.md).

To work on this library, start with [AGENTS.md](AGENTS.md).

The snake at the top is Petalfall. It was drawn with the tools of [Rattle Trail](https://github.com/jtrefry/rattle-trail), and is not in the game yet.

MIT License. See [LICENSE](LICENSE). An independent project, not affiliated with Anthropic.
